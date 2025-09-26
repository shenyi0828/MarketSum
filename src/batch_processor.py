#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
from typing import List, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Lock
from dotenv import load_dotenv
from file_processor import FileProcessor, SubtitleFileProcessor
from model_client import ModelClient, DoubaoClient, PromptManager

# Load environment variables from .env file
load_dotenv()


class BatchSummaryProcessor:
    """Facade class for batch processing subtitle files with AI model summarization"""
    
    def __init__(self, 
                 file_processor: FileProcessor,
                 model_client: ModelClient,
                 prompt_manager: PromptManager,
                 max_workers: int = 10):
        self.file_processor = file_processor
        self.model_client = model_client
        self.prompt_manager = prompt_manager
        self.max_workers = max_workers
        self.stats_lock = Lock()
        print(f"Initialized BatchSummaryProcessor with {max_workers} max workers")
    
    def process_directory(self, input_dir: str, output_dir: str) -> None:
        """Process all files in input directory and save summaries to output directory using multithreading"""
        print(f"Starting batch processing from {input_dir} to {output_dir} with {self.max_workers} workers")
        
        # Get files to process
        files_to_process = self.file_processor.get_files_to_process(input_dir)
        
        if not files_to_process:
            print("No files found to process in the input directory")
            return
        
        # Load prompt
        prompt = self.prompt_manager.get_prompt()
        
        # Process files using thread pool
        successful_count = 0
        failed_count = 0
        skipped_count = 0
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all tasks
            future_to_file = {executor.submit(self._process_single_file_safe, file_path, output_dir, prompt): file_path 
                             for file_path in files_to_process}
            
            # Process completed tasks
            for future in as_completed(future_to_file):
                file_path = future_to_file[future]
                try:
                    result = future.result()
                    with self.stats_lock:
                        if result == "success":
                            successful_count += 1
                        elif result == "skipped":
                            skipped_count += 1
                        else:
                            failed_count += 1
                except Exception as e:
                    print(f"Failed to process {file_path}: {str(e)}")
                    with self.stats_lock:
                        failed_count += 1
        
        print(f"Batch processing completed. Processed: {successful_count}, Skipped: {skipped_count}, Failed: {failed_count}")
    
    def _process_single_file_safe(self, input_file_path: str, output_dir: str, prompt: str) -> str:
        """Thread-safe wrapper for processing a single file"""
        try:
            return self._process_single_file(input_file_path, output_dir, prompt)
        except Exception as e:
            print(f"Error in thread processing {input_file_path}: {str(e)}")
            return "failed"
    
    def _process_single_file(self, input_file_path: str, output_dir: str, prompt: str) -> str:
        """Process a single file"""
        filename = os.path.basename(input_file_path)
        
        # Generate output path first to check if file already exists
        if hasattr(self.file_processor, 'get_output_path'):
            output_path = self.file_processor.get_output_path(input_file_path, output_dir)
        else:
            # Fallback method
            name_without_ext = os.path.splitext(filename)[0]
            output_path = os.path.join(output_dir, f"{name_without_ext}.txt")
        
        # Check if output file already exists
        if os.path.exists(output_path):
            print(f"Output file already exists, skipping: {os.path.basename(output_path)}")
            return "skipped"
        
        print(f"Processing file: {filename}...")
        
        # Read file content
        content = self.file_processor.read_file(input_file_path)
        
        if not content.strip():
            print(f"Warning: File {filename} is empty, skipping processing")
            return "skipped"
        
        # Generate summary with streaming
        self.model_client.generate_summary_streaming(content, prompt, output_path, self.file_processor)
        print(f"Summary generated and saved to: {os.path.basename(output_path)}")
        return "success"


def main():
    """Main function to run the batch processor"""
    # Configuration from environment variables
    SRT_DIR = os.environ.get("SRT_DIR", "srt")
    OUTPUT_DIR = os.environ.get("OUTPUT_DIR", "output")
    
    # Get current script directory and go up one level to project root
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    
    # Build absolute paths
    srt_path = os.path.join(project_root, SRT_DIR)
    output_path = os.path.join(project_root, OUTPUT_DIR)
    
    print("=== Market Summary Batch Processor ===")
    print(f"SRT directory: {srt_path}")
    print(f"Output directory: {output_path}")
    
    try:
        # Check if srt directory exists
        if not os.path.exists(srt_path):
            print(f"Error: SRT directory not found: {srt_path}")
            sys.exit(1)
        
        # Initialize components
        file_processor = SubtitleFileProcessor()
        model_client = DoubaoClient()
        prompt_manager = PromptManager()
        
        # Test model connection
        print("Testing model connection and API access...")
        if not model_client.test_connection():
            print("Error: Failed to connect to model. Please check your API key and network connection.")
            sys.exit(1)
        
        # Create batch processor
        batch_processor = BatchSummaryProcessor(
            file_processor=file_processor,
            model_client=model_client,
            prompt_manager=prompt_manager
        )
        
        # Process files
        batch_processor.process_directory(srt_path, output_path)
        
        print("\n=== Batch Processing Complete ===")
        
    except KeyboardInterrupt:
        print("\nBatch processing interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()