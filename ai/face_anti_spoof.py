"""
Module AI Nâng Cao - Phát hiện Khẩu Trang, Chống Giả Mạo, Kiểm Tra Ánh Sáng
=============================================================================
V3 AGGRESSIVE: Ngưỡng siêu nhạy, phát hiện ảnh điện thoại + khẩu trang mạnh.
"""
import cv2
import numpy as np


class FaceAnalyzer:
    """AI nâng cao: Chống giả mạo + Phát hiện khẩu trang (V3 Aggressive)"""

    def __init__(self):
        # === Ngưỡng Anti-Spoofing (SIÊU NHẠY) ===
        self.blur_threshold = 50.0       # Tăng: ảnh điện thoại thường mờ hơn mặt thật
        self.glare_threshold = 220.0     # Giảm: phát hiện lóa sáng sớm hơn
        self.glare_ratio_limit = 0.02    # Giảm: chỉ 2% lóa đã cảnh báo
        self.texture_threshold = 18.0    # Tăng: đòi hỏi kết cấu da tự nhiên cao hơn
        self.color_var_threshold = 20.0  # Tăng: đòi hỏi biến thiên màu tự nhiên hơn
        self.reflection_threshold = 0.15 # Phát hiện phản chiếu màn hình

        # === Ngưỡng Mask Detection (SIÊU NHẠY) ===
        self.skin_ratio_mask = 0.35      # Tăng: <35% da = khẩu trang (nhạy hơn)
        self.edge_density_mask = 0.08    # Giảm: biên ít hơn cũng phát hiện

        # === Ngưỡng Brightness ===
        self.dark_limit = 55
        self.bright_limit = 200

    # =========================================================================
    # ANTI-SPOOFING V3 (Chống giả mạo) - 7 lớp kiểm tra
    # =========================================================================
    def check_spoofing(self, face_roi):
        """
        Kiểm tra giả mạo V3 - 7 lớp, siêu nhạy:
        1. Laplacian Blur → ảnh in giấy
        2. Glare Analysis → màn hình điện thoại/TV
        3. Texture Analysis → da thật vs ảnh phẳng
        4. Color Channel Variance → ảnh giả màu đơn điệu
        5. Moiré Pattern FFT → hoa văn lưới từ màn hình
        6. Screen Reflection → phản chiếu ánh sáng từ màn hình
        7. Color Temperature → màn hình có ánh xanh đặc trưng
        """
        if face_roi is None or face_roi.size == 0:
            return False, "Không thấy mặt"

        gray = cv2.cvtColor(face_roi, cv2.COLOR_BGR2GRAY)
        h, w = gray.shape
        score = 0  # Tổng điểm (càng cao càng thật, max 100)
        reasons = []

        # --- Lớp 1: Laplacian Variance (độ nét) ---
        fm = cv2.Laplacian(gray, cv2.CV_64F).var()
        if fm < self.blur_threshold:
            reasons.append(f"Mờ ({fm:.0f})")
        else:
            score += 18

        # --- Lớp 2: Glare / Lóa sáng ---
        _, max_val, _, _ = cv2.minMaxLoc(gray)
        if max_val > self.glare_threshold:
            _, thresh = cv2.threshold(gray, int(self.glare_threshold), 255, cv2.THRESH_BINARY)
            glare_ratio = cv2.countNonZero(thresh) / float(gray.size)
            if glare_ratio > self.glare_ratio_limit:
                reasons.append(f"Lóa sáng ({glare_ratio*100:.1f}%)")
            else:
                score += 14
        else:
            score += 14

        # --- Lớp 3: Texture Analysis (kết cấu da) ---
        texture_score = self._compute_texture(gray)
        if texture_score < self.texture_threshold:
            reasons.append(f"Thiếu kết cấu ({texture_score:.1f})")
        else:
            score += 18

        # --- Lớp 4: Color Channel Variance ---
        b, g, r = cv2.split(face_roi)
        color_var = np.mean([np.std(b), np.std(g), np.std(r)])
        if color_var < self.color_var_threshold:
            reasons.append(f"Màu đơn điệu ({color_var:.1f})")
        else:
            score += 12

        # --- Lớp 5: Moiré Pattern FFT ---
        has_moire = self._detect_moire(gray)
        if has_moire:
            reasons.append("Moiré (màn hình)")
            score -= 10  # Phạt thêm nếu phát hiện moiré
        else:
            score += 12

        # --- Lớp 6: Screen Reflection (phản chiếu màn hình) ---
        has_reflection = self._detect_screen_reflection(gray)
        if has_reflection:
            reasons.append("Phản chiếu MH")
            score -= 5
        else:
            score += 14

        # --- Lớp 7: Color Temperature (màn hình xanh) ---
        is_screen_color = self._check_screen_color(face_roi)
        if is_screen_color:
            reasons.append("Ánh xanh MH")
            score -= 5
        else:
            score += 12

        # === Kết luận (ngưỡng cao = khó qua hơn) ===
        if score >= 75:
            return True, f"Mặt thật ({score}/100)"
        elif score >= 55:
            detail = ", ".join(reasons) if reasons else "Nghi ngờ"
            return False, f"⚠️ Nghi giả mạo: {detail} ({score}/100)"
        else:
            detail = ", ".join(reasons) if reasons else "Giả mạo"
            return False, f"🚫 GIẢ MẠO: {detail} ({score}/100)"

    def _compute_texture(self, gray):
        """Tính kết cấu bề mặt bằng gradient + micro-pattern"""
        h, w = gray.shape
        if h < 20 or w < 20:
            return 0.0
        gx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        gy = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        magnitude = np.sqrt(gx**2 + gy**2)

        # Chia thành 9 vùng (3x3) thay vì 4 → chi tiết hơn
        step_h, step_w = h // 3, w // 3
        region_means = []
        for i in range(3):
            for j in range(3):
                region = magnitude[i*step_h:(i+1)*step_h, j*step_w:(j+1)*step_w]
                if region.size > 0:
                    region_means.append(float(np.mean(region)))

        if len(region_means) < 4:
            return 0.0
        # Da thật: gradient phân bố KHÔNG đều (mũi, mắt, má khác nhau)
        diversity = float(np.std(region_means))
        avg_grad = float(np.mean(region_means))
        return diversity + avg_grad * 0.25

    def _detect_moire(self, gray):
        """Phát hiện Moiré Pattern (chụp từ màn hình) bằng FFT - V2 nhạy hơn"""
        h, w = gray.shape
        if h < 30 or w < 30:
            return False
        small = cv2.resize(gray, (128, 128))
        f = np.fft.fft2(small.astype(np.float32))
        fshift = np.fft.fftshift(f)
        magnitude = np.log(np.abs(fshift) + 1)
        # Loại bỏ trung tâm (low-freq) rộng hơn
        cy, cx = 64, 64
        r = 12
        magnitude[cy-r:cy+r, cx-r:cx+r] = 0
        peak = float(np.max(magnitude))
        avg = float(np.mean(magnitude))
        # Giảm ngưỡng từ 12 xuống 8 → nhạy hơn
        if avg > 0 and peak / (avg + 1e-6) > 8.0:
            return True
        return False

    def _detect_screen_reflection(self, gray):
        """Phát hiện phản chiếu ánh sáng từ bề mặt phẳng (màn hình)"""
        h, w = gray.shape
        if h < 20 or w < 20:
            return False
        # Tìm vùng cực sáng (highlight spots)
        _, bright_mask = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)
        bright_ratio = cv2.countNonZero(bright_mask) / float(gray.size)

        # Tìm gradient đột ngột (viền sáng/tối rõ = màn hình)
        lap = np.abs(cv2.Laplacian(gray, cv2.CV_64F))
        sharp_edges = (lap > 80).sum() / float(gray.size)

        # Màn hình: có vùng sáng + viền sắc nét đồng thời
        if bright_ratio > self.reflection_threshold and sharp_edges > 0.05:
            return True

        # Kiểm tra histogram: màn hình thường có histogram bi-modal (2 đỉnh)
        hist = cv2.calcHist([gray], [0], None, [32], [0, 256]).flatten()
        hist_norm = hist / (hist.sum() + 1e-6)
        peaks = np.sum(hist_norm > 0.08)  # Đếm bin có tần suất cao
        if peaks <= 3 and bright_ratio > 0.08:
            return True

        return False

    def _check_screen_color(self, face_roi):
        """Phát hiện ánh xanh đặc trưng của màn hình LCD/OLED"""
        b, g, r = cv2.split(face_roi)
        avg_b = float(np.mean(b))
        avg_g = float(np.mean(g))
        avg_r = float(np.mean(r))

        # Màn hình thường có blue channel cao hơn bất thường
        if avg_b > avg_r + 15 and avg_b > avg_g + 10:
            return True

        # Kiểm tra sự đồng đều màu bất thường (màn hình có backlight đều)
        b_std = float(np.std(b))
        g_std = float(np.std(g))
        r_std = float(np.std(r))
        color_uniformity = np.mean([b_std, g_std, r_std])
        if color_uniformity < 18:  # Quá đồng đều = không tự nhiên
            return True

        return False

    # =========================================================================
    # MASK DETECTION V3 (Phát hiện khẩu trang) - 5 lớp
    # =========================================================================
    def check_mask(self, face_roi):
        """
        Phát hiện khẩu trang V3 - 5 lớp, siêu nhạy:
        1. HSV Skin Color (nửa dưới)
        2. YCrCb Skin Color (nửa dưới)
        3. Edge Density (viền khẩu trang)
        4. Color Uniformity (khẩu trang thường 1 màu)
        5. Upper vs Lower face difference (so sánh nửa trên/dưới)
        """
        if face_roi is None or face_roi.size == 0:
            return False, "Không xác định"

        h, w = face_roi.shape[:2]
        if h < 10 or w < 10:
            return False, "Mặt quá nhỏ"

        # Nửa dưới (mũi + miệng + cằm) - mở rộng lên 40%
        lower_face = face_roi[int(h * 0.40):h, :]
        upper_face = face_roi[0:int(h * 0.40), :]
        lh, lw = lower_face.shape[:2]

        if lh < 5 or lw < 5:
            return False, "Không xác định"

        total_pixels = lh * lw
        votes = 0  # Phiếu bầu
        details = []

        # --- Layer 1: HSV Skin Detection ---
        hsv = cv2.cvtColor(lower_face, cv2.COLOR_BGR2HSV)
        mask_hsv1 = cv2.inRange(hsv, np.array([0, 30, 60]), np.array([25, 255, 255]))
        mask_hsv2 = cv2.inRange(hsv, np.array([160, 30, 60]), np.array([180, 255, 255]))
        mask_hsv = cv2.bitwise_or(mask_hsv1, mask_hsv2)
        skin_hsv = cv2.countNonZero(mask_hsv) / float(total_pixels)
        if skin_hsv < self.skin_ratio_mask:
            votes += 1
            details.append(f"HSV:{skin_hsv*100:.0f}%")

        # --- Layer 2: YCrCb Skin Detection ---
        ycrcb = cv2.cvtColor(lower_face, cv2.COLOR_BGR2YCrCb)
        mask_ycrcb = cv2.inRange(ycrcb, np.array([0, 133, 77]), np.array([255, 173, 127]))
        skin_ycrcb = cv2.countNonZero(mask_ycrcb) / float(total_pixels)
        if skin_ycrcb < self.skin_ratio_mask:
            votes += 1
            details.append(f"YCrCb:{skin_ycrcb*100:.0f}%")

        # --- Layer 3: Edge Density ---
        gray_lower = cv2.cvtColor(lower_face, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray_lower, 40, 120)
        edge_ratio = cv2.countNonZero(edges) / float(total_pixels)
        if edge_ratio > self.edge_density_mask:
            votes += 1
            details.append(f"Edge:{edge_ratio*100:.0f}%")

        # --- Layer 4: Color Uniformity (khẩu trang 1 màu) ---
        lower_std = float(np.std(lower_face))
        if lower_std < 30:  # Nửa dưới quá đồng đều màu = khẩu trang
            votes += 1
            details.append(f"Uniform:{lower_std:.0f}")

        # --- Layer 5: Upper vs Lower difference ---
        if upper_face.size > 0 and lower_face.size > 0:
            upper_mean = float(np.mean(upper_face))
            lower_mean = float(np.mean(lower_face))
            diff = abs(upper_mean - lower_mean)
            if diff > 25:  # Chênh lệch lớn = có vật che (khẩu trang)
                votes += 1
                details.append(f"Diff:{diff:.0f}")

        # === Kết luận: >= 2 phiếu = khẩu trang ===
        detail_str = ", ".join(details) if details else ""
        if votes >= 2:
            return True, f"🔴 KHẨU TRANG ({votes}/5 dấu hiệu: {detail_str})"
        return False, f"✅ Không KT (Da:{skin_hsv*100:.0f}%)"

    # =========================================================================
    # CAMERA QUALITY CHECKS
    # =========================================================================
    def check_blur(self, frame):
        """Kiểm tra mờ: Laplacian + Sobel kết hợp"""
        if frame is None or frame.size == 0:
            return True, "Không có hình ảnh", 0.0
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        lap_score = cv2.Laplacian(gray, cv2.CV_64F).var()
        sx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        sy = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        sobel_score = np.mean(np.sqrt(sx**2 + sy**2))
        combined = lap_score * 0.6 + sobel_score * 5.0
        if combined < 35.0:
            return True, f"📷 Camera mờ ({combined:.0f})", combined
        return False, f"📷 Nét OK ({combined:.0f})", combined

    def check_brightness(self, frame):
        """Kiểm tra ánh sáng + contrast"""
        if frame is None or frame.size == 0:
            return "error", "Không có hình ảnh", 0.0
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        avg = float(np.mean(gray))
        std = float(np.std(gray))
        if avg < self.dark_limit:
            return "dark", f"🌑 Thiếu sáng ({avg:.0f})", avg
        elif avg > self.bright_limit:
            return "bright", f"☀️ Quá sáng ({avg:.0f})", avg
        elif std < 25:
            return "low_contrast", f"🔲 Contrast thấp ({std:.0f})", avg
        return "ok", f"✅ Sáng tốt ({avg:.0f})", avg
