#!/usr/bin/env python3
"""
Cinematic Scroll Page Builder Engine
------------------------------------
A zero-dependency Python tool to generate self-contained, high-performance
interactive canvas scroll landing pages for product showcases.

Supports '--self-test' flag for automated verification.
"""

import os
import sys
import json
import argparse
import tempfile

TEMPLATE_HTML = """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ background: #08090a; color: #ffffff; font-family: system-ui, -apple-system, sans-serif; overflow-x: hidden; }}
        .scroll-container {{ height: {scroll_height}vh; position: relative; }}
        .sticky-wrapper {{ position: sticky; top: 0; height: 100vh; width: 100vw; display: flex; align-items: center; justify-content: center; overflow: hidden; }}
        canvas {{ max-width: 100%; max-height: 100%; object-fit: contain; }}
        .overlay-text {{ position: absolute; z-index: 10; text-align: center; pointer-events: none; transition: opacity 0.3s ease, transform 0.3s ease; }}
        .hero-title {{ font-size: 3.5rem; font-weight: 900; background: linear-gradient(135deg, #38bdf8, #818cf8); -webkit-background-clip: text; -webkit-text-fill-color: transparent; text-shadow: 0 10px 30px rgba(56,189,248,0.2); }}
        .hero-sub {{ font-size: 1.5rem; color: #94a3b8; margin-top: 1rem; }}
        .badge {{ display: inline-block; padding: 6px 16px; background: rgba(56,189,248,0.1); border: 1px solid rgba(56,189,248,0.3); color: #38bdf8; border-radius: 99px; font-size: 0.875rem; margin-bottom: 1rem; }}
    </style>
</head>
<body>
    <div class="scroll-container" id="scrollContainer">
        <div class="sticky-wrapper">
            <canvas id="scrubCanvas"></canvas>
            <div class="overlay-text" id="overlayText">
                <span class="badge">تفاعلي بالكامل</span>
                <h1 class="hero-title">{title}</h1>
                <p class="hero-sub">{subtitle}</p>
            </div>
        </div>
    </div>

    <script>
        (function() {{
            const canvas = document.getElementById('scrubCanvas');
            const ctx = canvas.getContext('2d');
            const overlay = document.getElementById('overlayText');
            const totalFrames = {total_frames};
            const frameUrls = {frame_urls_json};

            let images = [];

            canvas.width = {width};
            canvas.height = {height};

            function initFrames() {{
                if (frameUrls.length > 0) {{
                    frameUrls.forEach((src) => {{
                        const img = new Image();
                        img.src = src;
                        images.push(img);
                    }});
                }}
                renderFrame(0);
            }}

            function renderFrame(index) {{
                const frameIndex = Math.min(totalFrames - 1, Math.max(0, Math.floor(index)));
                ctx.clearRect(0, 0, canvas.width, canvas.height);

                if (images[frameIndex] && images[frameIndex].complete && images[frameIndex].naturalWidth !== 0) {{
                    ctx.drawImage(images[frameIndex], 0, 0, canvas.width, canvas.height);
                }} else {{
                    // Visual fallback engine for rendering dynamic frames
                    const progress = frameIndex / (totalFrames - 1);
                    const hue = Math.floor(200 + progress * 80);
                    
                    const gradient = ctx.createRadialGradient(
                        canvas.width/2, canvas.height/2, 50,
                        canvas.width/2, canvas.height/2, canvas.width/2
                    );
                    gradient.addColorStop(0, `hsl(${{hue}}, 80%, 25%)`);
                    gradient.addColorStop(1, '#08090a');
                    
                    ctx.fillStyle = gradient;
                    ctx.fillRect(0, 0, canvas.width, canvas.height);

                    // Dynamic element animation simulate 3D rotation
                    ctx.save();
                    ctx.translate(canvas.width / 2, canvas.height / 2);
                    ctx.rotate(progress * Math.PI * 2);
                    ctx.strokeStyle = '#38bdf8';
                    ctx.lineWidth = 6;
                    ctx.strokeRect(-150, -150, 300, 300);
                    ctx.restore();

                    ctx.fillStyle = '#ffffff';
                    ctx.font = 'bold 28px sans-serif';
                    ctx.textAlign = 'center';
                    ctx.fillText(`إطار العرض التفاعلي: ${{frameIndex + 1}} / ${{totalFrames}}`, canvas.width / 2, canvas.height / 2 + 220);
                }}

                // Control UI Overlay transitions based on scroll
                const progress = frameIndex / (totalFrames - 1);
                overlay.style.opacity = progress > 0.85 ? (1 - progress) * 6 : 1;
                overlay.style.transform = `translateY(${{-progress * 50}}px)`;
            }}

            window.addEventListener('scroll', () => {{
                const container = document.getElementById('scrollContainer');
                const maxScroll = container.scrollHeight - window.innerHeight;
                const currentScroll = window.scrollY;
                const progress = Math.min(1, Math.max(0, currentScroll / maxScroll));
                const frameIndex = Math.floor(progress * (totalFrames - 1));
                requestAnimationFrame(() => renderFrame(frameIndex));
            }});

            initFrames();
        }})();
    </script>
</body>
</html>
"""

def generate_cinematic_page(title, subtitle, total_frames=60, width=1920, height=1080, scroll_height=400, frame_urls=None):
    if frame_urls is None:
        frame_urls = []
    
    return TEMPLATE_HTML.format(
        title=title,
        subtitle=subtitle,
        total_frames=total_frames,
        width=width,
        height=height,
        scroll_height=scroll_height,
        frame_urls_json=json.dumps(frame_urls)
    )

def run_self_test():
    """Runs automated verification tests for the engine without leaving clutter."""
    print("=== [SELF-TEST] Executing Cinematic Scroll Builder Test Suite ===")
    
    # Test 1: Template Rendering Verification
    title = "تجربة منتج سينمائي"
    subtitle = "حرك الفأرة للتنقل بين إطارات الفيديو"
    html_output = generate_cinematic_page(title, subtitle, total_frames=45)
    
    assert f"<title>{title}</title>" in html_output, "FAILED: Title injection failed"
    assert "totalFrames = 45;" in html_output, "FAILED: Frame count setting failed"
    print("[PASS] Test 1: HTML structure & template rendering verified.")

    # Test 2: Output File Creation Test
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tmp:
        tmp_path = tmp.name
        tmp.write(html_output)
    
    assert os.path.exists(tmp_path), "FAILED: Temporary output file not created"
    file_size = os.path.getsize(tmp_path)
    assert file_size > 1000, f"FAILED: HTML output suspiciously small ({file_size} bytes)"
    os.remove(tmp_path)
    print(f"[PASS] Test 2: File IO verified ({file_size} bytes written and cleaned).")

    # Test 3: Frame URLs JSON Payload Test
    test_urls = ["https://example.com/frame1.jpg", "https://example.com/frame2.jpg"]
    html_with_urls = generate_cinematic_page(title, subtitle, frame_urls=test_urls)
    assert json.dumps(test_urls) in html_with_urls, "FAILED: Frame URL payload injection failed"
    print("[PASS] Test 3: Dynamic frame URLs configuration verified.")

    print("\n>>> ALL TESTS PASSED SUCCESSFULLY! The tool is ready for immediate deployment. <<<")
    return True

def main():
    parser = argparse.ArgumentParser(description="Cinematic Scroll Landing Page Engine")
    parser.add_argument("--self-test", action="store_true", help="Run internal validation test suite")
    parser.add_argument("--title", type=str, default="تجربة تجسيد المنتجات التفاعلية", help="Page title")
    parser.add_argument("--subtitle", type=str, default="قم بالتمرير للأسفل لاستكشاف التفاصيل السينمائية", help="Page subtitle")
    parser.add_argument("--frames", type=int, default=60, help="Total animation frames count")
    parser.add_argument("--output", type=str, default="cinematic_scroll.html", help="Target HTML file path")

    args = parser.parse_args()

    if args.self_test:
        success = run_self_test()
        sys.exit(0 if success else 1)

    html_code = generate_cinematic_page(
        title=args.title,
        subtitle=args.subtitle,
        total_frames=args.frames
    )

    with open(args.output, "w", encoding="utf-8") as f:
        f.write(html_code)

    print(f"[SUCCESS] Cinematic Landing Page generated successfully: {args.output}")

if __name__ == "__main__":
    main()
