# gps2location4pic

A simple Python tool to read GPS coordinates from image EXIF data and convert them into human-readable addresses using the Amap (Gaode) API. It can also write the obtained address back into the image metadata.

## Features

- Extract GPS coordinates from `.jpg` / `.jpeg` images.
- Reverse geocode coordinates to get addresses (via Amap API).
- Write the address into the image's EXIF metadata.

## Requirements

```
pip install piexif pillow requests
```

## Usage

1. Get an Amap API key.
2. Edit `AMAP_KEY` and `folder_path` in the script.
3. Run:

```
python gps2location4pic.py
```