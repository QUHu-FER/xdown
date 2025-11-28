import requests
import tempfile
import os
import json

def download_twitter_video(url):
    # Method 1: Scrape langsung dari Twitter API (PRIORITAS)
    try:
        result = scrape_twitter_media(url)
        if result:
            return result
    except Exception as e:
        print(f"Twitter API error: {str(e)}")
    
    # Method 2: Gunakan FxTwitter API
    try:
        result = download_via_fxtwitter(url)
        if result:
            return result
    except Exception as e:
        print(f"FxTwitter error: {str(e)}")
    
    return None, None

def scrape_twitter_media(url):
    """Scrape media langsung dari Twitter - METODE UTAMA"""
    try:
        tweet_id = url.split('/')[-1].split('?')[0]
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'authorization': 'Bearer AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA'
        }
        
        guest_response = requests.post('https://api.twitter.com/1.1/guest/activate.json', headers=headers, timeout=10)
        guest_token = guest_response.json().get('guest_token')
        
        if guest_token:
            headers['x-guest-token'] = guest_token
            
            api_url = f'https://api.twitter.com/1.1/statuses/show.json?id={tweet_id}&tweet_mode=extended'
            response = requests.get(api_url, headers=headers, timeout=10)
            data = response.json()
            
            if 'extended_entities' in data and 'media' in data['extended_entities']:
                media_list = data['extended_entities']['media']
                files = []
                media_type = None
                
                for media in media_list:
                    if media['type'] == 'photo':
                        media_type = 'photo'
                        img_url = media['media_url_https'] + ':large'
                        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.jpg')
                        img_data = requests.get(img_url, timeout=30).content
                        temp_file.write(img_data)
                        temp_file.close()
                        files.append(temp_file.name)
                    
                    elif media['type'] == 'video' or media['type'] == 'animated_gif':
                        media_type = 'video'
                        variants = media['video_info']['variants']
                        best_variant = max(
                            [v for v in variants if v.get('content_type') == 'video/mp4'],
                            key=lambda x: x.get('bitrate', 0)
                        )
                        video_url = best_variant['url']
                        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4')
                        video_data = requests.get(video_url, stream=True, timeout=60)
                        for chunk in video_data.iter_content(chunk_size=8192):
                            temp_file.write(chunk)
                        temp_file.close()
                        return temp_file.name, 'video'
                
                if files and media_type == 'photo':
                    return files, 'photo'
                    
    except Exception as e:
        print(f"Twitter scrape failed: {str(e)}")
    
    return None

def download_via_fxtwitter(url):
    """Download via FxTwitter API - METODE CADANGAN"""
    try:
        # Ganti domain twitter.com dengan fxtwitter.com
        fx_url = url.replace('twitter.com', 'api.fxtwitter.com').replace('x.com', 'api.fxtwitter.com')
        
        response = requests.get(fx_url, timeout=10)
        data = response.json()
        
        if 'tweet' in data:
            tweet_data = data['tweet']
            
            # Cek foto
            if 'media' in tweet_data and 'photos' in tweet_data['media']:
                photos = tweet_data['media']['photos']
                files = []
                for photo in photos:
                    img_url = photo['url']
                    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.jpg')
                    img_data = requests.get(img_url, timeout=30).content
                    temp_file.write(img_data)
                    temp_file.close()
                    files.append(temp_file.name)
                
                if files:
                    return files, 'photo'
            
            # Cek video
            if 'media' in tweet_data and 'videos' in tweet_data['media']:
                videos = tweet_data['media']['videos']
                if videos:
                    video_url = videos[0]['url']
                    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4')
                    video_data = requests.get(video_url, stream=True, timeout=60)
                    for chunk in video_data.iter_content(chunk_size=8192):
                        temp_file.write(chunk)
                    temp_file.close()
                    return temp_file.name, 'video'
                    
    except Exception as e:
        print(f"FxTwitter failed: {str(e)}")
    
    return None
