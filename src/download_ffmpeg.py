import os
import urllib.request
import zipfile
import shutil

url = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
zip_path = "ffmpeg.zip"
extract_path = "ffmpeg_temp"
dest_path = "ffmpeg"

print("Downloading FFmpeg from gyan.dev...")
try:
    urllib.request.urlretrieve(url, zip_path)
    print("Download completed. Extracting zip file...")
    
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_path)
    
    ffmpeg_bin_dir = None
    for root, dirs, files in os.walk(extract_path):
        if "ffmpeg.exe" in files:
            ffmpeg_bin_dir = root
            print(f"Found FFmpeg binaries in: {ffmpeg_bin_dir}")
            os.makedirs(dest_path, exist_ok=True)
            for f in files:
                shutil.copy(os.path.join(ffmpeg_bin_dir, f), os.path.join(dest_path, f))
            break
            
    if os.path.exists(dest_path) and "ffmpeg.exe" in os.listdir(dest_path):
        print("FFmpeg has been successfully installed in the './ffmpeg' directory.")
    else:
        print("Error: Could not locate ffmpeg.exe in extracted archive.")
        
finally:
    if os.path.exists(zip_path):
        os.remove(zip_path)
    if os.path.exists(extract_path):
        shutil.rmtree(extract_path)
    print("Cleanup of temporary files completed.")
