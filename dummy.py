
import requests
import urllib3
import base64

# disable SSL warning because WebAPI uses self-signed certificate
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Default SecuGen demo license
SECUGEN_LICENSE = "hE/78I5oOUJnm5fa5zDDRrEJb5tdqU71AVe+/Jc2RK0="

URL = "https://localhost:8443/SGIFPCapture"


def capture_fingerprint():

    params = {
        "Timeout": "10000",
        "Quality": "50",
        "licstr": SECUGEN_LICENSE,
        "templateFormat": "ISO",
        "imageWSQRate": "0.75"
    }

    try:
        response = requests.post(URL, data=params, verify=False)

        if response.status_code != 200:
            print("HTTP Error:", response.status_code)
            return

        result = response.json()

        if result["ErrorCode"] != 0:
            print("Fingerprint Capture Error:", result["ErrorCode"])
            return

        print("\nFingerprint Capture Success\n")

        print("Device Serial Number:", result["SerialNumber"])
        print("Image Height:", result["ImageHeight"])
        print("Image Width:", result["ImageWidth"])
        print("Image DPI:", result["ImageDPI"])
        print("Image Quality:", result["ImageQuality"])
        print("NFIQ:", result["NFIQ"])

        template = result["TemplateBase64"]
        bmp_image = result["BMPBase64"]

        print("\nTemplate (first 100 chars):")
        print(template[:100])

        # Save fingerprint image
        img_bytes = base64.b64decode(bmp_image)

        with open("fingerprint.bmp", "wb") as f:
            f.write(img_bytes)

        print("\nFingerprint image saved as fingerprint.bmp")

    except Exception as e:
        print("Error:", e)


if __name__ == "__main__":
    capture_fingerprint()
