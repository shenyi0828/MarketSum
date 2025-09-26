from abc import ABC, abstractmethod
import os
from typing import List, Tuple


class FileProcessor(ABC):
    """Abstract base class for file processing"""
    
    @abstractmethod
    def read_file(self, file_path: str) -> str:
        """Read content from file"""
        pass
    
    @abstractmethod
    def write_file(self, file_path: str, content: str) -> None:
        """Write content to file"""
        pass
    
    @abstractmethod
    def write_file_streaming_start(self, file_path: str) -> object:
        """Start streaming write to file, returns a file handle"""
        pass
    
    @abstractmethod
    def write_file_streaming_chunk(self, file_handle: object, chunk: str) -> None:
        """Write a chunk of content during streaming"""
        pass
    
    @abstractmethod
    def write_file_streaming_end(self, file_handle: object) -> None:
        """End streaming write and close file"""
        pass
    
    @abstractmethod
    def get_files_to_process(self, directory: str) -> List[str]:
        """Get list of files to process from directory"""
        pass


class SubtitleFileProcessor(FileProcessor):
    """Concrete implementation for subtitle file processing"""
    
    def __init__(self, supported_extensions: List[str] = None):
        self.supported_extensions = supported_extensions or ['.txt', '.srt', '.vtt']
        print(f"Initialized SubtitleFileProcessor with extensions: {self.supported_extensions}")
    
    def read_file(self, file_path: str) -> str:
        """Read subtitle file content"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
                print(f"Successfully read file: {file_path}")
                return content
        except Exception as e:
            print(f"Error reading file {file_path}: {str(e)}")
            raise
    
    def write_file(self, file_path: str, content: str) -> None:
        """Write summary content to file"""
        try:
            # Ensure output directory exists
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            with open(file_path, 'w', encoding='utf-8') as file:
                file.write(content)
                print(f"Successfully wrote file: {file_path}")
        except Exception as e:
            print(f"Error writing file {file_path}: {str(e)}")
            raise
    
    def write_file_streaming_start(self, file_path: str) -> object:
        """Start streaming write to file, returns a file handle"""
        try:
            # Ensure output directory exists
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            # Open file for streaming write and return the handle
            file_handle = open(file_path, 'w', encoding='utf-8')
            print(f"Started streaming write to: {file_path}")
            return file_handle
        except Exception as e:
            print(f"Error starting streaming write to {file_path}: {str(e)}")
            raise
    
    def write_file_streaming_chunk(self, file_handle: object, chunk: str) -> None:
        """Write a chunk of content during streaming"""
        try:
            if file_handle:
                file_handle.write(chunk)
                file_handle.flush()  # Ensure immediate write
        except Exception as e:
            print(f"Error writing streaming chunk: {str(e)}")
            raise
    
    def write_file_streaming_end(self, file_handle: object) -> None:
        """End streaming write and close file"""
        try:
            if file_handle:
                file_handle.close()
                print(f"Completed streaming write and closed file")
                print("Successfully completed streaming write")
        except Exception as e:
            print(f"Error ending streaming write: {str(e)}")
            # Ensure file is closed even on error
            if self._streaming_file:
                try:
                    self._streaming_file.close()
                except:
                    pass
                self._streaming_file = None
            raise
    
    def get_files_to_process(self, directory: str) -> List[str]:
        """Get all subtitle files from srt subdirectories"""
        files_to_process = []
        
        if not os.path.exists(directory):
            print(f"Directory does not exist: {directory}")
            return files_to_process
        
        try:
            # Scan all subdirectories in srt folder
            for subdir_name in os.listdir(directory):
                subdir_path = os.path.join(directory, subdir_name)
                if os.path.isdir(subdir_path):
                    print(f"Scanning subdirectory: {subdir_name}")
                    # Scan files in each subdirectory
                    for filename in os.listdir(subdir_path):
                        file_path = os.path.join(subdir_path, filename)
                        if os.path.isfile(file_path):
                            _, ext = os.path.splitext(filename)
                            if ext.lower() in self.supported_extensions:
                                files_to_process.append(file_path)
                                print(f"Found file to process: {subdir_name}/{filename}")
            
            print(f"Total files found: {len(files_to_process)}")
            return files_to_process
            
        except Exception as e:
            print(f"Error scanning directory {directory}: {str(e)}")
            raise
    
    def get_output_path(self, input_path: str, output_dir: str) -> str:
        """Generate output file path: srt/<mid>/a.srt -> output/summary/<mid>/a.txt"""
        # Extract mid (subdirectory name) and filename
        path_parts = input_path.split(os.sep)
        
        # Find srt directory index
        srt_index = -1
        for i, part in enumerate(path_parts):
            if part == 'srt':
                srt_index = i
                break
        
        if srt_index == -1 or srt_index + 1 >= len(path_parts):
            # Fallback to original behavior if path structure is unexpected
            filename = os.path.basename(input_path)
            name_without_ext = os.path.splitext(filename)[0]
            output_filename = f"{name_without_ext}.txt"
            return os.path.join(output_dir, output_filename)
        
        # Extract mid (subdirectory after srt) and filename
        mid = path_parts[srt_index + 1]
        filename = os.path.basename(input_path)
        name_without_ext = os.path.splitext(filename)[0]
        
        # Create output path: output/summary/<mid>/filename.txt
        output_subdir = os.path.join(output_dir, "summary", mid)
        output_filename = f"{name_without_ext}.txt"
        return os.path.join(output_subdir, output_filename)