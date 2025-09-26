#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Bilibili UP Master History Subtitle Downloader

Downloads all historical video subtitles from a specified UP master.
Saves subtitles to srt/{up_id}/ directory.

Usage:
    python download_up_history.py
"""

import os
from bilibili_downloader import BilibiliSubtitleDownloader
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def main():
    """
    Main function to download UP master's all historical video subtitles.
    """
    print("=== Bilibili UP Master History Subtitle Downloader ===")
    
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
    
    # Get UP master ID from environment variable
    up_id_str = os.getenv('UP_MASTER_ID')
    
    if not up_id_str:
        print("\nUP_MASTER_ID not found in environment variables.")
        print("Please set UP_MASTER_ID in .env file:")
        print("UP_MASTER_ID=your_up_master_id_here")
        print("\nOr enter it manually:")
        
        try:
            up_id_str = input("Enter UP master ID (mid): ").strip()
            if not up_id_str:
                print("Error: UP master ID is required!")
                return
        except KeyboardInterrupt:
            print("\nOperation cancelled by user.")
            return
    
    # Validate UP master ID
    try:
        if not up_id_str.isdigit():
            print("Error: UP master ID must be a number!")
            return
        up_id = int(up_id_str)
        print(f"Using UP master ID: {up_id}")
    except Exception as e:
        print(f"Error: Invalid UP master ID - {e}")
        return
    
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
        print(f"\nStarting download for UP master {up_id}...")
        print(f"Subtitles will be saved to: srt/{up_id}/")
        
        successful, total = downloader.download_up_master_all_subtitles(up_id)
        failed = total - successful
        
        print("\n=== Download Complete ===")
        print(f"Successful downloads: {successful}")
        print(f"Failed downloads: {failed}")
        print(f"Total processed: {total}")
        
        if successful > 0:
            print(f"\nSubtitles saved to: srt/{up_id}/")
        
    except KeyboardInterrupt:
        print("\nDownload interrupted by user.")
    except Exception as e:
        print(f"Error: Download failed - {e}")
    
    print("\nThank you for using Bilibili Subtitle Downloader!")


if __name__ == "__main__":
    main()