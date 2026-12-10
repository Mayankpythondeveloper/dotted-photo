import base64
import os
import webbrowser

with open("photo.jpeg", "rb") as img_file:
  b64_img = base64.b64encode(img_file.read()).decode("utf-8")

html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>HD Constellation Particle Portrait</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            -webkit-tap-highlight-color: transparent;
            user-select: none;
        }}
        html, body {{
            width: 100%;
            height: 100%;
            overflow: hidden;
            background: radial-gradient(circle at center, #111625 0%, #050608 100%);
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: space-between;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, monospace;
            color: #e0e6ed;
            touch-action: none;
        }}
        .stage {{
            flex: 1;
            width: 100%;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 12px;
            perspective: 900px;
        }}
        .canvas-wrapper {{
            transition: transform 0.12s ease-out;
            transform-style: preserve-3d;
            display: flex;
            align-items: center;
            justify-content: center;
        }}
        canvas {{
            box-shadow: 0 15px 45px rgba(0, 0, 0, 0.85), 0 0 25px rgba(0, 255, 170, 0.18);
            border: 1px solid rgba(255, 255, 255, 0.14);
            border-radius: 14px;
            background: #07080c;
            max-width: 100%;
            max-height: 100%;
        }}
        .hud-panel {{
            width: 96%;
            max-width: 540px;
            margin-bottom: 14px;
            display: flex;
            flex-direction: column;
            gap: 10px;
            background: rgba(14, 18, 28, 0.92);
            padding: 12px 14px;
            border-radius: 18px;
            border: 1px solid rgba(0, 255, 163, 0.28);
            backdrop-filter: blur(14px);
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.7);
            z-index: 10;
        }}
        .btn-row {{
            display: flex;
            gap: 8px;
            overflow-x: auto;
            scrollbar-width: none;
            justify-content: space-between;
        }}
        .btn-row::-webkit-scrollbar {{ display: none; }}
        button {{
            flex: 1;
            white-space: nowrap;
            background: rgba(26, 31, 46, 0.95);
            color: #00ffa3;
            border: 1px solid rgba(0, 255, 163, 0.45);
            padding: 9px 10px;
            border-radius: 10px;
            cursor: pointer;
            font-family: inherit;
            font-size: 12px;
            font-weight: 600;
            transition: all 0.15s;
        }}
        button:active, button.active {{
            background: #00ffa3;
            color: #050608;
            box-shadow: 0 0 12px rgba(0, 255, 163, 0.5);
        }}
        .sliders-row {{
            display: flex;
            gap: 10px;
            justify-content: space-between;
            align-items: center;
            padding-top: 2px;
        }}
        .slider-group {{
            flex: 1;
            display: flex;
            align-items: center;
            gap: 5px;
            font-size: 11px;
            color: #a0aab8;
        }}
        input[type="range"] {{
            flex: 1;
            accent-color: #00ffa3;
            height: 6px;
            cursor: pointer;
            min-width: 38px;
        }}
    </style>
</head>
<body>
    <div class="stage" id="stage">
        <div class="canvas-wrapper" id="wrapper">
            <canvas id="canvas"></canvas>
        </div>
    </div>

    <div class="hud-panel">
        <div class="btn-row">
            <button id="btn-web" class="active" onclick="setMode('web')">HD Web</button>
            <button id="btn-dots" onclick="setMode('dots')">HD Dots</button>
            <button id="btn-signs" onclick="setMode('signs')">Signs</button>
            <button onclick="cycleTheme()"><span id="theme-name">Original</span></button>
        </div>
        <div class="btn-row">
            <button onclick="triggerVortex()">Vortex</button>
            <button onclick="triggerExplode()">Explode</button>
            <button onclick="downloadArt()">Save Photo</button>
        </div>
        <div class="sliders-row">
            <div class="slider-group">
                <span>Clarity</span>
                <input type="range" id="claritySlider" min="0" max="0.65" step="0.05" value="0.30">
            </div>
            <div class="slider-group">
                <span>Web</span>
                <input type="range" id="webSlider" min="5" max="18" step="1" value="10">
            </div>
            <div class="slider-group">
                <span>Size</span>
                <input type="range" id="sizeSlider" min="0.6" max="2.0" step="0.1" value="1.15">
            </div>
            <div class="slider-group">
                <span>Touch</span>
                <input type="range" id="forceSlider" min="25" max="160" step="5" value="80">
            </div>
        </div>
    </div>

    <script>
        const canvas = document.getElementById('canvas');
        const ctx = canvas.getContext('2d');
        const wrapper = document.getElementById('wrapper');
        const stage = document.getElementById('stage');
        const img = new Image();
        img.src = "data:image/jpeg;base64,{b64_img}";

        let particles = [];
        let mode = 'web';
        const themes = ['Original', 'Matrix', 'Cyberpunk', 'Gold'];
        let themeIndex = 0;

        const chars = "$@B%8&WM#*oahkbdpqwmZO0QLCJUYXzcvunxrjft/\\\\|()1{{}}[]?-_+~<>i!lI;:,\\"^`'. ";
        const pointer = {{ x: null, y: null, radius: 80 }};
        let sizeMultiplier = 1.15;
        let maxLinkDist = 10;
        let clarityAlpha = 0.30;
        let isScattered = false;

        document.getElementById('claritySlider').addEventListener('input', (e) => {{
            clarityAlpha = parseFloat(e.target.value);
        }});
        document.getElementById('webSlider').addEventListener('input', (e) => {{
            maxLinkDist = parseInt(e.target.value);
        }});
        document.getElementById('sizeSlider').addEventListener('input', (e) => {{
            sizeMultiplier = parseFloat(e.target.value);
        }});
        document.getElementById('forceSlider').addEventListener('input', (e) => {{
            pointer.radius = parseInt(e.target.value);
        }});

        function updatePointer(clientX, clientY) {{
            const rect = canvas.getBoundingClientRect();
            const scaleX = canvas.width / rect.width;
            const scaleY = canvas.height / rect.height;
            pointer.x = (clientX - rect.left) * scaleX;
            pointer.y = (clientY - rect.top) * scaleY;

            const centerX = window.innerWidth / 2;
            const centerY = window.innerHeight / 2;
            const rotateY = ((clientX - centerX) / centerX) * 7;
            const rotateX = -((clientY - centerY) / centerY) * 7;
            wrapper.style.transform = `rotateX(${{rotateX}}deg) rotateY(${{rotateY}}deg)`;
        }}

        function resetPointer() {{
            pointer.x = null;
            pointer.y = null;
            wrapper.style.transform = `rotateX(0deg) rotateY(0deg)`;
        }}

        canvas.addEventListener('mousemove', (e) => updatePointer(e.clientX, e.clientY));
        canvas.addEventListener('mouseleave', resetPointer);

        canvas.addEventListener('touchstart', (e) => {{
            if (e.touches.length > 0) updatePointer(e.touches[0].clientX, e.touches[0].clientY);
        }}, {{ passive: false }});

        canvas.addEventListener('touchmove', (e) => {{
            e.preventDefault();
            if (e.touches.length > 0) updatePointer(e.touches[0].clientX, e.touches[0].clientY);
        }}, {{ passive: false }});

        canvas.addEventListener('touchend', resetPointer);

        window.addEventListener('deviceorientation', (e) => {{
            if (e.gamma !== null && e.beta !== null && pointer.x === null) {{
                const tiltY = Math.max(-10, Math.min(10, e.gamma * 0.3));
                const tiltX = Math.max(-10, Math.min(10, (e.beta - 45) * 0.25));
                wrapper.style.transform = `rotateX(${{-tiltX}}deg) rotateY(${{tiltY}}deg)`;
            }}
        }});

        img.onload = function() {{
            const availW = stage.clientWidth - 20;
            const availH = stage.clientHeight - 20;
            const scale = Math.min(availW / img.width, availH / img.height);

            // High-DPI crisp rendering
            const dpr = Math.min(window.devicePixelRatio || 1, 2);
            const displayW = Math.floor(img.width * scale);
            const displayH = Math.floor(img.height * scale);

            canvas.style.width = displayW + 'px';
            canvas.style.height = displayH + 'px';
            canvas.width = Math.floor(displayW * dpr);
            canvas.height = Math.floor(displayH * dpr);

            ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
            const imageData = ctx.getImageData(0, 0, canvas.width, canvas.height);
            ctx.clearRect(0, 0, canvas.width, canvas.height);

            // High-density particle grid for sharp facial details
            const gap = Math.max(3, Math.floor(3 * dpr));
            for (let y = 0; y < canvas.height; y += gap) {{
                for (let x = 0; x < canvas.width; x += gap) {{
                    const index = (y * canvas.width + x) * 4;
                    const r = imageData.data[index];
                    const g = imageData.data[index + 1];
                    const b = imageData.data[index + 2];
                    const brightness = (r + g + b) / 3;

                    const charIndex = Math.floor((brightness / 256) * chars.length);
                    const symbol = chars[chars.length - 1 - charIndex] || '.';

                    particles.push({{
                        x: canvas.width / 2 + (Math.random() - 0.5) * canvas.width,
                        y: canvas.height / 2 + (Math.random() - 0.5) * canvas.height,
                        originX: x,
                        originY: y,
                        vx: 0,
                        vy: 0,
                        r: r, g: g, b: b,
                        brightness: brightness,
                        baseSize: ((brightness / 255) * 1.4 + 0.75) * dpr,
                        symbol: symbol,
                        ease: 0.08 + Math.random() * 0.04,
                        friction: 0.84
                    }});
                }}
            }}
            animate();
        }};

        function setMode(newMode) {{
            mode = newMode;
            ['web', 'dots', 'signs'].forEach(m => {{
                document.getElementById('btn-' + m).classList.toggle('active', m === newMode);
            }});
        }}

        function cycleTheme() {{
            themeIndex = (themeIndex + 1) % themes.length;
            document.getElementById('theme-name').innerText = themes[themeIndex];
        }}

        function triggerExplode() {{
            const cx = canvas.width / 2;
            const cy = canvas.height / 2;
            particles.forEach(p => {{
                const angle = Math.atan2(p.y - cy, p.x - cx);
                const force = 18 + Math.random() * 28;
                p.vx = Math.cos(angle) * force;
                p.vy = Math.sin(angle) * force;
            }});
        }}

        function triggerVortex() {{
            const cx = canvas.width / 2;
            const cy = canvas.height / 2;
            particles.forEach(p => {{
                const dx = p.x - cx;
                const dy = p.y - cy;
                const angle = Math.atan2(dy, dx) + Math.PI / 2;
                p.vx = Math.cos(angle) * 30;
                p.vy = Math.sin(angle) * 30;
            }});
        }}

        function downloadArt() {{
            const link = document.createElement('a');
            link.download = 'hd_constellation_portrait.png';
            link.href = canvas.toDataURL();
            link.click();
        }}

        function getRGB(p) {{
            const theme = themes[themeIndex];
            if (theme === 'Original') return [p.r, p.g, p.b];
            if (theme === 'Matrix') return [0, Math.min(255, Math.floor(p.brightness * 1.35)), Math.floor(p.brightness * 0.3)];
            if (theme === 'Cyberpunk') return p.brightness > 130 ? [0, 245, 255] : [255, 0, 128];
            if (theme === 'Gold') return [Math.min(255, Math.floor(p.brightness * 1.4)), Math.floor(p.brightness * 1.05), 30];
        }}

        function animate() {{
            ctx.fillStyle = '#07080c';
            ctx.fillRect(0, 0, canvas.width, canvas.height);

            let totalDisplacement = 0;
            const dpr = Math.min(window.devicePixelRatio || 1, 2);
            const scaledRadius = pointer.radius * dpr;
            const scaledMaxDist = maxLinkDist * dpr;

            const fontSize = Math.max(6, Math.floor(7 * dpr * sizeMultiplier));
            ctx.font = `bold ${{fontSize}}px Courier New`;
            ctx.textAlign = 'center';

            // Update physics first to measure how settled the portrait is
            for (let i = 0; i < particles.length; i++) {{
                let p = particles[i];

                if (pointer.x !== null) {{
                    let dx = pointer.x - p.x;
                    let dy = pointer.y - p.y;
                    let dist = Math.sqrt(dx * dx + dy * dy);
                    if (dist < scaledRadius) {{
                        let force = (scaledRadius - dist) / scaledRadius;
                        let angle = Math.atan2(dy, dx);
                        p.vx -= Math.cos(angle) * force * 12 * dpr;
                        p.vy -= Math.sin(angle) * force * 12 * dpr;
                    }}
                }}

                p.vx += (p.originX - p.x) * p.ease;
                p.vy += (p.originY - p.y) * p.ease;
                p.vx *= p.friction;
                p.vy *= p.friction;
                p.x += p.vx;
                p.y += p.vy;

                totalDisplacement += Math.abs(p.originX - p.x) + Math.abs(p.originY - p.y);
            }}

            // Subtle crisp image under-glow when particles settle (disappears when exploded/touched)
            const avgDisp = totalDisplacement / particles.length;
            if (clarityAlpha > 0 && themes[themeIndex] === 'Original' && avgDisp < 18 * dpr) {{
                const settleFactor = Math.max(0, 1 - avgDisp / (18 * dpr));
                ctx.save();
                ctx.globalAlpha = clarityAlpha * settleFactor;
                ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
                ctx.restore();
            }}

            // Draw particles
            for (let i = 0; i < particles.length; i++) {{
                let p = particles[i];
                const [r, g, b] = getRGB(p);
                ctx.fillStyle = `rgb(${{r}},${{g}},${{b}})`;

                if (mode === 'signs') {{
                    ctx.fillText(p.symbol, p.x, p.y);
                }} else {{
                    ctx.beginPath();
                    ctx.arc(p.x, p.y, p.baseSize * sizeMultiplier, 0, Math.PI * 2);
                    ctx.fill();
                }}
            }}

            // Constellation Web lines
            if (mode === 'web') {{
                ctx.lineWidth = 0.65 * dpr;
                const maxDistSq = scaledMaxDist * scaledMaxDist;
                for (let i = 0; i < particles.length; i++) {{
                    const p1 = particles[i];
                    if (p1.brightness < 22) continue;
                    const [r, g, b] = getRGB(p1);

                    const limit = Math.min(particles.length, i + 75);
                    for (let j = i + 1; j < limit; j++) {{
                        const p2 = particles[j];
                        const dx = p1.x - p2.x;
                        if (Math.abs(dx) > scaledMaxDist) continue;
                        const dy = p1.y - p2.y;
                        if (Math.abs(dy) > scaledMaxDist) continue;

                        const distSq = dx * dx + dy * dy;
                        if (distSq < maxDistSq) {{
                            const alpha = (1 - Math.sqrt(distSq) / scaledMaxDist) * 0.5;
                            ctx.strokeStyle = `rgba(${{r}},${{g}},${{b}},${{alpha.toFixed(2)}})`;
                            ctx.beginPath();
                            ctx.moveTo(p1.x, p1.y);
                            ctx.lineTo(p2.x, p2.y);
                            ctx.stroke();
                        }}
                    }}
                }}
            }}

            requestAnimationFrame(animate);
        }}
    </script>
</body>
</html>
"""

output_file = os.path.abspath("animated_portrait.html")
with open(output_file, "w", encoding="utf-8") as f:
  f.write(html_content)

print(f"HD Constellation Portrait ready: {output_file}")
webbrowser.open(f"file:///{output_file}")