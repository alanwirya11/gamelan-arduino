import os
import shutil
import subprocess
import requests
import argparse
import sys
import time

# FQBN sesuai spesifikasi Anda
DEFAULT_FQBN = "esp32:esp32:esp32s3:CDCOnBoot=cdc,PartitionScheme=min_spiffs"

def compile_firmware(project_dir, fqbn):
    print(f"[*] Compiling firmware (Incremental)...")
    main_ino_dir = os.path.join(project_dir, "main")
    build_dir = os.path.join(main_ino_dir, "build")
    
    # KITA TIDAK LAGI MENGHAPUS FOLDER BUILD DI SINI UNTUK MEMPERCEPAT PROSES
    
    # Menambahkan flag -j untuk kompilasi paralel (menggunakan semua core CPU)
    cmd = f'arduino-cli compile --fqbn {fqbn} "{main_ino_dir}" --build-path "{build_dir}" -j 0'
    # print(f"[debug] Executing: {cmd}")
    
    # Run arduino-cli compile
    result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
    
    print(f"[debug] Compilation finished with return code: {result.returncode}")
    
    if result.returncode != 0:
        print("[!] Kompilasi gagal.")
        print("STDOUT:", result.stdout)
        print("STDERR:", result.stderr)
        return None, None
        
    bin_path = os.path.join(build_dir, "main.ino.bin")
    if not os.path.exists(bin_path):
        print(f"[!] Binary file not found at {bin_path}")
        return None, None
    
    return bin_path, build_dir

def upload_and_cleanup(bin_path, device_ip):
    url = f"http://{device_ip}/update"
    
    try:
        print(f"[*] Mengirim firmware ke {url}...")
        with open(bin_path, 'rb') as f:
            # Mengirim permintaan POST dengan file biner.
            # Kita set timeout yang sangat singkat karena kita tahu ESP akan langsung restart.
            requests.post(url, data=f, headers={'Content-Type': 'application/octet-stream'}, timeout=1)
    except requests.exceptions.Timeout:
        # Timeout diharapkan karena ESP32 me-restart dirinya sendiri saat OTA selesai.
        pass
    except Exception as e:
        print(f"[!] Error saat upload: {e}")
        return
    
    print("[*] Firmware terkirim. Menunggu 15 detik...")
    time.sleep(15)
    print("[+] Program selesai.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("ip")
    args = parser.parse_args()
    
    bin_file, _ = compile_firmware(os.getcwd(), DEFAULT_FQBN)
    
    if bin_file:
        upload_and_cleanup(bin_file, args.ip)
    else:
        sys.exit(1)
