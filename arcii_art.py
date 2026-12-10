from PIL import Image, ImageEnhance, ImageOps

# 70-level detailed character ramp (Darkest se Lightest)
ASCII_CHARS = (
    "$@B%8&WM#*oahkbdpqwmZO0QLCJUYXzcvunxrjft/\\|()1{}[]?-_+~<>i!lI;:,\"^`'. "
)


def generate_detailed_ascii(
    image_path="photo.jpeg", output_txt="detailed_portrait.txt", width=180
):
  img = Image.open(image_path).convert("L")

  # Auto-contrast aur sharpness taaki face aur arches ke edges sharp rahein
  img = ImageOps.autocontrast(img, cutoff=1)
  img = ImageEnhance.Contrast(img).enhance(1.3)
  img = ImageEnhance.Sharpness(img).enhance(2.2)

  # Aspect ratio adjust karna (terminal characters height mein ~2x lambe hote hain)
  orig_w, orig_h = img.size
  aspect_ratio = orig_h / orig_w
  new_height = int(aspect_ratio * width * 0.50)

  # High-quality LANCZOS resampling se details preserve karna
  img = img.resize((width, new_height), Image.Resampling.LANCZOS)

  pixels = img.getdata()
  char_len = len(ASCII_CHARS)

  # Har pixel ko accurate sign mein map karna
  ascii_str = "".join(
      [ASCII_CHARS[int((pixel / 256) * char_len)] for pixel in pixels]
  )

  # Lines mein split karna
  ascii_image = "\n".join(
      [ascii_str[i : (i + width)] for i in range(0, len(ascii_str), width)]
  )

  # Terminal mein print karna
  print(ascii_image)

  # File mein save karna
  with open(output_txt, "w", encoding="utf-8") as f:
    f.write(ascii_image)

  print(
      f"\n[Done] Full detailed ASCII art '{output_txt}' mein save ho gaya hai!"
  )


if __name__ == "__main__":
  generate_detailed_ascii("photo.jpeg", width=180)