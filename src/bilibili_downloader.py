#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Bilibili Subtitle Downloader

A module for downloading subtitles from Bilibili videos.
Supports downloading all historical videos from a UP master or yesterday's videos from multiple UP masters.
"""

import os
import json
import time
import requests
import asyncio
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from pathlib import Path
from tqdm import tqdm

try:
    from bilibili_api import Credential
    from bilibili_api.user import User, VideoOrder
    from bilibili_api.video import Video
except ImportError:
    print("Error: bilibili-api-python not installed. Please run: pip install bilibili-api-python")
    raise




class BilibiliSubtitleDownloader:
    """Bilibili subtitle downloader with rate limiting and error handling."""
    
    def __init__(self, sessdata: str, bili_jct: str, buvid3: str, 
                 base_dir: str = "srt", delay: float = 0.5):
        """
        Initialize the downloader.
        
        Args:
            sessdata: SESSDATA from browser cookies
            bili_jct: bili_jct from browser cookies  
            buvid3: buvid3 from browser cookies
            base_dir: Base directory for saving subtitles
            delay: Delay between API calls to avoid rate limiting
        """
        self.credential = Credential(sessdata=sessdata, bili_jct=bili_jct, buvid3=buvid3)
        self.base_dir = Path(base_dir)
        self.delay = delay
        self.base_dir.mkdir(exist_ok=True)
        
        # Statistics
        self.stats = {
            'total_videos': 0,
            'successful_downloads': 0,
            'failed_downloads': 0,
            'no_subtitle_videos': 0
        }
    
    def _safe_filename(self, filename: str) -> str:
        """Convert filename to safe format by replacing illegal characters."""
        illegal_chars = ['/', '\\', ':', '*', '?', '"', '<', '>', '|']
        for char in illegal_chars:
            filename = filename.replace(char, '_')
        return filename[:200]  # Limit length
    
    def _sec_to_srt_time(self, seconds: float) -> str:
        """Convert seconds to SRT time format (HH:MM:SS,mmm)."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        milliseconds = int((seconds - int(seconds)) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{milliseconds:03d}"
    
    def _json_to_srt(self, json_content: Dict) -> str:
        """Convert Bilibili JSON subtitle to SRT format."""
        srt_lines = []
        
        if 'body' not in json_content:
            return ""
            
        for idx, item in enumerate(json_content['body'], 1):
            start_time = self._sec_to_srt_time(item['from'])
            end_time = self._sec_to_srt_time(item['to'])
            content = item['content'].strip()
            
            srt_lines.extend([
                str(idx),
                f"{start_time} --> {end_time}",
                content,
                ""
            ])
        
        return "\n".join(srt_lines)
    
    def _get_video_subtitle_url(self, bvid: str) -> Optional[str]:
        """Get subtitle URL for a video, preferring Chinese subtitles."""
        try:
            video = Video(bvid=bvid, credential=self.credential)
            # Get cid first (page_index=0 for first page)
            cid = asyncio.run(video.get_cid(page_index=0))
            subtitle_info = asyncio.run(video.get_subtitle(cid=cid))
            
            # Check if subtitle_info is None or empty
            if not subtitle_info or not subtitle_info.get('subtitles'):
                return None
            
            # Prefer Chinese subtitles
            for subtitle in subtitle_info['subtitles']:
                if subtitle.get('lan') in ['zh-CN', 'zh-Hans', 'zh']:
                    return subtitle['subtitle_url']
            
            # Fallback to first available subtitle
            return subtitle_info['subtitles'][0]['subtitle_url']
            
        except Exception as e:
            print(f"Error getting subtitle for {bvid}: {e}")
            return None
    
    def _download_and_convert_subtitle(self, subtitle_url: str, save_path: Path) -> bool:
        """Download subtitle from URL and convert to SRT format."""
        try:
            # Fix URL if it starts with //
            if subtitle_url.startswith('//'):
                subtitle_url = 'https:' + subtitle_url
            
            response = requests.get(subtitle_url, timeout=30)
            response.raise_for_status()
            
            json_data = response.json()
            srt_content = self._json_to_srt(json_data)
            
            if not srt_content:
                print(f"Warning: Empty subtitle content for {save_path.name}")
                return False
            
            # Ensure parent directory exists
            save_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(save_path, 'w', encoding='utf-8') as f:
                f.write(srt_content)
            
            return True
            
        except Exception as e:
            print(f"Error downloading/converting subtitle: {e}")
            return False
    
    def _download_subtitle_hybrid(self, bvid: str, save_path: Path, missing_file: Path) -> bool:
        """Download subtitle using Bilibili API."""
        # Try Bilibili API
        subtitle_url = self._get_video_subtitle_url(bvid)
        if subtitle_url:
            if self._download_and_convert_subtitle(subtitle_url, save_path):
                return True
            else:
                print(f"Bilibili API download failed for {bvid}")
        else:
            print(f"No subtitle available via Bilibili API for {bvid}")
        
        # Download failed, record to missing.txt
        video_url = f"https://www.bilibili.com/video/{bvid}"
        self._write_missing_video(missing_file, video_url)
        return False
    
    def _write_missing_video(self, missing_file: Path, video_url: str):
        """Write a missing video URL to the missing.txt file immediately."""
        try:
            with open(missing_file, 'a', encoding='utf-8') as f:
                f.write(f"{video_url}\n")
        except Exception as e:
            print(f"Error writing to missing file: {e}")
    
    def _get_up_all_videos(self, up_mid: int) -> List[Dict]:
        """Get all videos from a UP master."""
        try:
            user = User(up_mid, credential=self.credential)
            videos = []
            page = 1
            
            print(f"Fetching video list for UP master {up_mid}...")
            
            while True:
                try:
                    # Use asyncio.run to handle async call
                    result = asyncio.run(user.get_videos(pn=page, order=VideoOrder.PUBDATE))  # Sort by time desc
                    vlist = result.get('list', {}).get('vlist', [])
                    
                    if not vlist:
                        break
                    
                    videos.extend(vlist)
                    print(f"Fetched page {page}, total videos: {len(videos)}")
                    page += 1
                    
                    time.sleep(self.delay)  # Rate limiting
                    
                except Exception as e:
                    print(f"Error fetching page {page}: {e}")
                    break
            
            return videos
            
        except Exception as e:
            print(f"Error getting videos for UP master {up_mid}: {e}")
            return []
    
    def _get_yesterday_videos(self, up_mid: int) -> List[Dict]:
        """Get videos published yesterday by a UP master."""
        all_videos = self._get_up_all_videos(up_mid)
        
        # Calculate yesterday's date range
        yesterday = datetime.now() - timedelta(days=1)
        yesterday_start = yesterday.replace(hour=0, minute=0, second=0, microsecond=0)
        yesterday_end = yesterday.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        yesterday_videos = []
        
        for video in all_videos:
            # Convert created timestamp to datetime
            created_time = datetime.fromtimestamp(video['created'])
            
            if yesterday_start <= created_time <= yesterday_end:
                yesterday_videos.append(video)
        
        return yesterday_videos
    
    def download_up_master_all_subtitles(self, up_mid: int) -> Tuple[int, int]:
        """
        Download all historical video subtitles for a UP master.
        
        Args:
            up_mid: UP master's user ID
            
        Returns:
            Tuple of (successful_downloads, total_videos)
        """
        print(f"Starting download for UP master {up_mid}...")
        
        # Create directory with UP master ID prefix
        save_dir = self.base_dir / f"up_{up_mid}"
        save_dir.mkdir(exist_ok=True)
        
        # Create missing.txt file path and delete old one
        missing_file = save_dir / "missing.txt"
        if missing_file.exists():
            missing_file.unlink()
            print(f"Deleted old missing.txt file")
        
        # Get all videos
        videos = self._get_up_all_videos(up_mid)
        if not videos:
            print(f"No videos found for UP master {up_mid}")
            return 0, 0
        
        print(f"Found {len(videos)} videos, starting subtitle download...")
        
        successful = 0
        
        for video in tqdm(videos, desc="Downloading subtitles"):
            bvid = video['bvid']
            title = self._safe_filename(video['title'])
            
            # Create filename without BV suffix
            filename = f"{title}.srt"
            save_path = save_dir / filename
            
            # Skip if already exists
            if save_path.exists():
                print(f"Subtitle already exists: {filename}")
                successful += 1
                continue
            
            # Use hybrid download approach
            if self._download_subtitle_hybrid(bvid, save_path, missing_file):
                print(f"Successfully downloaded: {filename}")
                successful += 1
                self.stats['successful_downloads'] += 1
            else:
                print(f"Failed to download: {filename}")
                self.stats['failed_downloads'] += 1
            
            time.sleep(self.delay)  # Rate limiting
        
        self.stats['total_videos'] += len(videos)
        print(f"\nCompleted! Downloaded {successful}/{len(videos)} subtitles for UP master {up_mid}")
        return successful, len(videos)
    
    def download_subtitle(self, bvid: str, output_dir: str = None) -> bool:
        """
        Download subtitle for a single video.
        
        Args:
            bvid: Video BVID (e.g., 'BV1MSWwzcECg')
            output_dir: Optional output directory, defaults to base_dir
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Use provided output_dir or default base_dir
            save_dir = Path(output_dir) if output_dir else self.base_dir
            save_dir.mkdir(exist_ok=True)
            
            # Create missing.txt file path
            missing_file = save_dir / "missing.txt"
            
            # Create filename (we'll get title from video info if possible)
            try:
                video = Video(bvid=bvid, credential=self.credential)
                video_info = asyncio.run(video.get_info())
                title = self._safe_filename(video_info['title'])
                filename = f"{title}.srt"
            except:
                # Fallback to using BVID as filename
                filename = f"{bvid}.srt"
            
            save_path = save_dir / filename
            
            # Use hybrid download approach
            success = self._download_subtitle_hybrid(bvid, save_path, missing_file)
            
            if success:
                print(f"Successfully downloaded subtitle: {filename}")
                self.stats['successful_downloads'] += 1
            else:
                print(f"Failed to download subtitle for: {bvid}")
                self.stats['failed_downloads'] += 1
            
            self.stats['total_videos'] += 1
            return success
            
        except Exception as e:
            print(f"Error downloading subtitle for {bvid}: {e}")
            return False
    
    def download_multiple_up_yesterday_subtitles(self, up_mids: List[int]) -> Tuple[int, int]:
        """
        Download yesterday's video subtitles from multiple UP masters.
        
        Args:
            up_mids: List of UP master user IDs
            
        Returns:
            Tuple of (successful_downloads, total_videos)
        """
        yesterday_str = (datetime.now() - timedelta(days=1)).strftime("%Y%m%d")
        print(f"Starting download for yesterday's videos ({yesterday_str}) from {len(up_mids)} UP masters...")
        
        # Create directory with date prefix
        save_dir = self.base_dir / f"date_{yesterday_str}"
        save_dir.mkdir(exist_ok=True)
        
        # Create missing.txt file path and delete old one
        missing_file = save_dir / "missing.txt"
        if missing_file.exists():
            missing_file.unlink()
            print(f"Deleted old missing.txt file")
        
        total_successful = 0
        total_videos = 0
        
        for up_mid in up_mids:
            print(f"\nProcessing UP master {up_mid}...")
            
            # Get yesterday's videos
            videos = self._get_yesterday_videos(up_mid)
            if not videos:
                print(f"No videos found for UP master {up_mid} yesterday")
                continue
            
            print(f"Found {len(videos)} videos from yesterday")
            
            for video in videos:
                bvid = video['bvid']
                title = self._safe_filename(video['title'])
                
                # Create filename with UP master ID but without BV suffix
                filename = f"up{up_mid}_{title}.srt"
                save_path = save_dir / filename
                
                # Skip if already exists
                if save_path.exists():
                    print(f"Subtitle already exists: {filename}")
                    total_successful += 1
                    continue
                
                # Use hybrid download approach
                if self._download_subtitle_hybrid(bvid, save_path, missing_file):
                    print(f"Successfully downloaded: {filename}")
                    total_successful += 1
                    self.stats['successful_downloads'] += 1
                else:
                    print(f"Failed to download: {filename}")
                    self.stats['failed_downloads'] += 1
                
                time.sleep(self.delay)  # Rate limiting
            
            total_videos += len(videos)
        
        self.stats['total_videos'] += total_videos
        print(f"\nCompleted! Downloaded {total_successful}/{total_videos} subtitles for yesterday's videos")
        return total_successful, total_videos
    
    def print_statistics(self):
        """Print download statistics."""
        print("\n" + "="*50)
        print("DOWNLOAD STATISTICS")
        print("="*50)
        print(f"Total videos processed: {self.stats['total_videos']}")
        print(f"Successful downloads: {self.stats['successful_downloads']}")
        print(f"Failed downloads: {self.stats['failed_downloads']}")
        print(f"Videos without subtitles: {self.stats['no_subtitle_videos']}")
        
        if self.stats['total_videos'] > 0:
            success_rate = (self.stats['successful_downloads'] / self.stats['total_videos']) * 100
            print(f"Success rate: {success_rate:.1f}%")
        print("="*50)