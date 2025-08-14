import piexif
from PIL import Image
import requests
import os

AMAP_KEY = ""

def dms_to_decimal(dms, ref):
    degrees = dms[0][0] / dms[0][1]
    minutes = dms[1][0] / dms[1][1]
    seconds = dms[2][0] / dms[2][1]
    decimal = degrees + minutes / 60 + seconds / 3600
    if ref in ['S', 'W']:
        decimal = -decimal
    return decimal

def get_gps_coords(image_path):
    exif_dict = piexif.load(image_path)
    gps_data = exif_dict.get("GPS", {})
    if not gps_data or 2 not in gps_data or 4 not in gps_data:
        return None
    lat = dms_to_decimal(gps_data[2], gps_data[1].decode())
    lon = dms_to_decimal(gps_data[4], gps_data[3].decode())
    return lat, lon

def reverse_geocode_amap(lat, lon, key, lang="en"):
    url = "https://restapi.amap.com/v3/geocode/regeo"
    params = {
        "location": f"{lon},{lat}",
        "key": key,
        "radius": 1000,
        "extensions": "base",
        "output": "JSON",
        "lang": lang
    }
    try:
        response = requests.get(url, params=params, timeout=5)
        data = response.json()
        if data.get("status") == "1":
            return data["regeocode"]["formatted_address"]
        else:
            print(f"Amap API error: {data.get('info')}")
            return ""
    except Exception as e:
        print(f"Request failed: {e}")
        return ""

def write_addresses(image_path, cn_address, en_address):
    exif_dict = piexif.load(image_path)
    if 41729 in exif_dict["Exif"]:
        print("Existing GPSAreaInformation(41729) found. Removing.")
        del exif_dict['Exif'][41729]
    exif_dict["0th"][0x9C9C] = cn_address.encode("utf-16le") + b'\x00\x00'
    exif_bytes = piexif.dump(exif_dict)
    piexif.insert(exif_bytes, image_path)
    print(f"Address written: {image_path}")

def process_folder(folder):
    for filename in os.listdir(folder):
        if filename.lower().endswith((".jpg", ".jpeg")):
            path = os.path.join(folder, filename)
            coords = get_gps_coords(path)
            if coords:
                lat, lon = coords
                print(f"{filename} - Latitude: {lat}, Longitude: {lon}")
                cn_addr = reverse_geocode_amap(lat, lon, key=AMAP_KEY, lang="zh_cn")
                print(f"Chinese address: {cn_addr}")
                write_addresses(path, cn_addr, cn_addr)
            else:
                print(f"{filename} has no GPS data, skipped.")

if __name__ == "__main__":
    folder_path = "" 
    process_folder(folder_path)
