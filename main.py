import cv2
import numpy as np

def _make_demo_frame(t: int, w: int = 640, h: int = 480) -> np.ndarray:
    """Physics simulation scene: pendulum bob, drifting agents, tilted page, and walking silhouette."""
    bg = np.full((h, w, 3), (26, 22, 18), dtype=np.uint8)
    # Subtle perspective room backdrop
    horizon = int(h * 0.66)
    cv2.rectangle(bg, (0, 0), (w, horizon), (42, 36, 30), -1)
    for j in range(-5, 6):
        cv2.line(bg, (w // 2 + j * 28, horizon), (w // 2 + j * 140, h), (58, 52, 46), 1)
    # Floating tilted document card
    doc_angle = np.sin(t * 0.04) * 0.22
    dw, dh = 96, 126
    cx_d, cy_d = int(w * 0.22), int(h * 0.34)
    c, s = np.cos(doc_angle), np.sin(doc_angle)
    pts = np.array([
        [cx_d + (-dw * c + dh * s) * 0.5, cy_d + (-dw * s - dh * c) * 0.5],
        [cx_d + (dw * c + dh * s) * 0.5, cy_d + (dw * s - dh * c) * 0.5],
        [cx_d + (dw * c - dh * s) * 0.5, cy_d + (dw * s + dh * c) * 0.5],
        [cx_d + (-dw * c - dh * s) * 0.5, cy_d + (-dw * s + dh * c) * 0.5],
    ], dtype=np.int32)
    cv2.fillConvexPoly(bg, pts, (238, 241, 246))
    # Swinging gravity pendulum bob
    piv = (int(w * 0.72), int(h * 0.12))
    theta = np.sin(t * 0.11) * 0.68
    arm = int(h * 0.42)
    bob = (int(piv[0] + np.sin(theta) * arm), int(piv[1] + np.cos(theta) * arm))
    cv2.line(bg, piv, bob, (180, 185, 195), 2, cv2.LINE_AA)
    cv2.circle(bg, bob, 24, (20, 200, 240), -1)
    cv2.circle(bg, (bob[0] - 6, bob[1] - 6), 8, (180, 250, 255), -1)
    # Drifting autonomous circular agents
    for i in range(4):
        ax = int((t * (4 + i * 1.5) + i * 165) % w)
        ay = int(h * (0.24 + 0.18 * i) + np.sin(t * 0.08 + i) * 28)
        col = [(230, 190, 60), (90, 210, 90), (220, 90, 210), (190, 195, 205)][i]
        cv2.circle(bg, (ax, ay), 16 + i * 4, col, -1)
    # Articulated walking figure silhouette
    fx = int(w * 0.5 + np.sin(t * 0.06) * (w * 0.24))
    fy = int(h * 0.88 - abs(np.sin(t * 0.18)) * 8)
    leg = int(np.sin(t * 0.18) * 22)
    cv2.line(bg, (fx - 10, fy - 76), (fx - 12 - leg, fy), (55, 65, 80), 14, cv2.LINE_AA)
    cv2.line(bg, (fx + 10, fy - 76), (fx + 12 + leg, fy), (55, 65, 80), 14, cv2.LINE_AA)
    cv2.rectangle(bg, (fx - 26, fy - 156), (fx + 26, fy - 74), (210, 215, 222), -1)
    cv2.circle(bg, (fx, fy - 184), 24, (150, 190, 230), -1)
    return bg


def _open_source(args):
    import os
    if args.demo:
        return None, None
    if args.input:
        if not os.path.exists(args.input):
            raise FileNotFoundError(f"Input path not found: {args.input}")
        img = cv2.imread(args.input)
        if img is not None:
            return None, img
        cap = cv2.VideoCapture(args.input)
        if not cap.isOpened():
            raise RuntimeError(f"Failed to open video input: {args.input}")
        return cap, None
    cap = cv2.VideoCapture(args.camera)
    return cap, None


def _run_loop(args, title: str, process_fn, key_fn=None):
    cap, static_img = _open_source(args)
    frame_idx = 0
    last_out = None
    is_full = bool(getattr(args, "fullscreen", False))
    if not args.headless:
        cv2.namedWindow(title, cv2.WINDOW_NORMAL)
        if is_full:
            cv2.setWindowProperty(title, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
    try:
        while True:
            if static_img is not None:
                frame = static_img.copy()
            elif cap is not None and cap.isOpened():
                ok, frame = cap.read()
                if not ok:
                    break
            else:
                frame = _make_demo_frame(frame_idx)

            out = process_fn(frame, frame_idx)
            last_out = out
            frame_idx += 1

            if args.save_frame and frame_idx >= args.max_frames:
                cv2.imwrite(args.save_frame, out)
                break
            if args.max_frames and frame_idx >= args.max_frames:
                break
            if not args.headless:
                cv2.imshow(title, out)
                key = cv2.waitKey(1 if static_img is None else 30) & 0xFF
                if key in (ord("q"), 27):
                    break
                if key == ord("f"):
                    is_full = not is_full
                    cv2.setWindowProperty(
                        title,
                        cv2.WND_PROP_FULLSCREEN,
                        cv2.WINDOW_FULLSCREEN if is_full else cv2.WINDOW_NORMAL,
                    )
                if key == ord("s"):
                    cv2.imwrite(f"{title.lower().replace(' ', '_')}_{frame_idx}.png", out)
                if key_fn is not None:
                    key_fn(key)
    finally:
        if cap is not None:
            cap.release()
        if not args.headless:
            cv2.destroyAllWindows()
    if args.save_frame and last_out is not None and frame_idx < args.max_frames:
        cv2.imwrite(args.save_frame, last_out)


def _base_parser(desc: str):
    import argparse
    p = argparse.ArgumentParser(description=desc)
    p.add_argument("--camera", type=int, default=0, help="Webcam index")
    p.add_argument("--input", type=str, default=None, help="Path to image or video")
    p.add_argument("--demo", "--sim", dest="demo", action="store_true", help="Run built-in physics simulation feed")
    p.add_argument("--headless", action="store_true", help="Disable GUI window")
    p.add_argument("--max-frames", type=int, default=0, help="Stop after N frames (0=unlimited)")
    p.add_argument("--save-frame", type=str, default=None, help="Save final frame to PNG")
    p.add_argument("--fullscreen", action="store_true", help="Open display window in fullscreen")
    return p


def order_pts(pts):
    rect = np.zeros((4, 2), dtype=np.float32)
    s = pts.sum(axis=1)
    rect[0] = pts[np.argmin(s)]
    rect[2] = pts[np.argmax(s)]
    d = np.diff(pts, axis=1)
    rect[1] = pts[np.argmin(d)]
    rect[3] = pts[np.argmax(d)]
    return rect

def main():
    args = _base_parser("Smart 4-point document scanner").parse_args()
    state = {"bw": True}

    def process(frame, idx):
        h, w = frame.shape[:2]
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(cv2.GaussianBlur(gray, (5, 5), 0), 50, 150)
        cnts, _ = cv2.findContours(edges, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
        cnts = sorted(cnts, key=cv2.contourArea, reverse=True)[:8]
        quad = None
        for c in cnts:
            peri = cv2.arcLength(c, True)
            approx = cv2.approxPolyDP(c, 0.02 * peri, True)
            if len(approx) == 4 and cv2.contourArea(approx) > 3000:
                quad = approx.reshape(4, 2).astype(np.float32)
                break
        out = frame.copy()
        if quad is not None:
            pts = order_pts(quad)
            cv2.polylines(out, [pts.astype(np.int32)], True, (0, 255, 100), 3)
            dst = np.array([[0, 0], [220, 0], [220, 280], [0, 280]], dtype=np.float32)
            m = cv2.getPerspectiveTransform(pts, dst)
            warp = cv2.warpPerspective(frame, m, (220, 280))
            if state["bw"]:
                wg = cv2.cvtColor(warp, cv2.COLOR_BGR2GRAY)
                warp = cv2.cvtColor(cv2.adaptiveThreshold(wg, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                                          cv2.THRESH_BINARY, 11, 7), cv2.COLOR_GRAY2BGR)
            pw, ph = min(220, max(60, w // 3)), min(280, max(80, h - 40))
            if pw != 220 or ph != 280:
                warp = cv2.resize(warp, (pw, ph))
            if h > ph + 16 and w > pw + 16:
                out[12:12 + ph, w - 12 - pw:w - 12] = warp
                cv2.rectangle(out, (w - 12 - pw, 12), (w - 12, 12 + ph), (0, 255, 100), 2)
        cv2.putText(out, "SMART DOC SCANNER  [b] toggle B&W", (12, h - 14),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
        return out

    def on_key(k):
        if k == ord("b"):
            state["bw"] = not state["bw"]

    _run_loop(args, "CV Smart Doc Scanner", process, on_key)

if __name__ == "__main__":
    main()
