#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Bilibili Yesterday Videos Subtitle Downloader

Downloads subtitles from videos published yesterday by multiple UP masters.
Saves subtitles to srt/{date}/ directory.

Usage:
    python download_yesterday_videos.py
"""

import os
from datetime import datetime, timedelta
from bilibili_downloader import BilibiliSubtitleDownloader
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def main():
    """
    Main function to download yesterday's video subtitles from multiple UP masters.
    """
    print("=== Bilibili Yesterday Videos Subtitle Downloader ===")
    
    # Get credentials from environment variables or user input
    sessdata = os.getenv('BILIBILI_SESSDATA')
    bili_jct = os.getenv('BILIBILI_BILI_JCT')
    buvid3 = os.getenv('BILIBILI_BUVID3')
    
    if not all([sessdata, bili_jct, buvid3]):
        print("\nCredentials not found in environment variables.")
        print("Please set the following environment variables in .env file:")
        print("BILIBILI_SESSDATA=your_sessdata_value")
        print("BILIBILI_BILI_JCT=your_bili_jct_value")
        print("BILIBILI_BUVID3=your_buvid3_value")
        print("\nOr enter them manually:")
        
        sessdata = input("Enter SESSDATA: ").strip()
        bili_jct = input("Enter bili_jct: ").strip()
        buvid3 = input("Enter buvid3: ").strip()
        
        if not all([sessdata, bili_jct, buvid3]):
            print("Error: All credentials are required!")
            return
    
    # Get UP master IDs from environment variable
    up_ids_str = os.getenv('UP_MASTER_IDS')
    
    if up_ids_str:
        # Parse comma-separated UP master IDs from environment variable
        try:
            up_ids = []
            for up_id_str in up_ids_str.split(','):
                up_id_str = up_id_str.strip()
                if up_id_str and up_id_str.isdigit():
                    up_ids.append(int(up_id_str))
                elif up_id_str:
                    print(f"Warning: Invalid UP master ID '{up_id_str}' in environment variable, skipping...")
            
            if up_ids:
                print(f"Using UP master IDs from environment: {up_ids}")
            else:
                print("Error: No valid UP master IDs found in UP_MASTER_IDS environment variable!")
                up_ids = None
        except Exception as e:
            print(f"Error parsing UP_MASTER_IDS environment variable: {e}")
            up_ids = None
    else:
        up_ids = None
    
    # Fallback to manual input if environment variable not set or invalid
    if not up_ids:
        print("\nUP_MASTER_IDS not found in environment variables.")
        print("Please set UP_MASTER_IDS in .env file (comma-separated):")
        print("UP_MASTER_IDS=123456,789012,345678")
        print("\nOr enter them manually:")
        
        try:
            print("Enter UP master IDs (one per line, press Enter twice to finish):")
            up_ids = []
            while True:
                up_id = input("UP master ID: ").strip()
                if not up_id:
                    break
                if not up_id.isdigit():
                    print("Warning: UP master ID must be a number! Skipping...")
                    continue
                up_ids.append(int(up_id))
            
            if not up_ids:
                print("Error: At least one UP master ID is required!")
                return
                
        except KeyboardInterrupt:
            print("\nOperation cancelled by user.")
            return
        except Exception as e:
            print(f"Error: Invalid input - {e}")
            return
    
    print(f"\nWill process {len(up_ids)} UP masters: {up_ids}")
    
    # Initialize downloader
    try:
        downloader = BilibiliSubtitleDownloader(
            sessdata=sessdata,
            bili_jct=bili_jct,
            buvid3=buvid3,
            base_dir="srt",
            delay=0.5
        )
        print(f"\nInitialized downloader successfully.")
    except Exception as e:
        print(f"Error: Failed to initialize downloader - {e}")
        return
    
    # Download subtitles
    try:
        yesterday = datetime.now() - timedelta(days=1)
        date_str = yesterday.strftime("%Y-%m-%d")
        
        print(f"\nSearching for videos published on {date_str}...")
        print(f"Subtitles will be saved to: srt/{date_str}/")
        
        successful, total = downloader.download_multiple_up_yesterday_subtitles(up_ids)
        failed = total - successful
        
        print("\n=== Download Complete ===")
        print(f"Successful downloads: {successful}")
        print(f"Failed downloads: {failed}")
        print(f"Total processed: {total}")
        
        if successful > 0:
            print(f"\nSubtitles saved to: srt/{date_str}/")
        else:
            print(f"\nNo videos found published on {date_str} or no subtitles available.")
        
    except KeyboardInterrupt:
        print("\nDownload interrupted by user.")
    except Exception as e:
        print(f"Error: Download failed - {e}")
    
    print("\nThank you for using Bilibili Subtitle Downloader!")


if __name__ == "__main__":
    main()