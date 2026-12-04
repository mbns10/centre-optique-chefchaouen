#!/bin/bash
cd "/Users/mac/Desktop/centre optique chefchaoune"
mkdir -p assets/images/products/collection

for g in femme homme; do
  for f in "assets/images/products/livit $g"/*.HEIC; do
    if [ ! -f "$f" ]; then continue; fi
    b=$(basename "$f" .HEIC)
    # Extract model number and position using grep
    model=$(echo "$b" | grep -oE 'lunette [0-9]+' | grep -oE '[0-9]+')
    position=$(echo "$b" | grep -oE 'postion [0-9]+' | grep -oE '[0-9]+')
    
    if [ -n "$model" ] && [ -n "$position" ]; then
      out="assets/images/products/collection/$g-$(printf '%02d' $model)-$position.webp"
      echo "Converting: $b -> $out"
      sips -s format jpeg -Z 1600 "$f" --out /tmp/t.jpg >/dev/null 2>&1 && cwebp -q 80 /tmp/t.jpg -o "$out" >/dev/null 2>&1
    fi
  done
done

echo "Done. Files created:"
ls assets/images/products/collection | head
