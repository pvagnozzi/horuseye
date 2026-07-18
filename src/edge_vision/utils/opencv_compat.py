# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""OpenCV compatibility helpers with a numpy-only fallback."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from types import SimpleNamespace
from typing import Any

import numpy as np

try:  # pragma: no cover - exercised implicitly when OpenCV is installed.
    import cv2 as _cv2  # type: ignore[import-not-found]
except ImportError:  # pragma: no cover - executed in this environment.
    _cv2 = None


COLOR_BGR2GRAY = 6
THRESH_BINARY = 0
RETR_EXTERNAL = 0
CHAIN_APPROX_SIMPLE = 0
FONT_HERSHEY_SIMPLEX = 0


@dataclass(slots=True)
class _FallbackVideoCapture:
    index: int

    def read(self) -> tuple[bool, np.ndarray | None]:
        return False, None

    def release(self) -> None:
        return None


@dataclass(slots=True)
class _FallbackBackgroundSubtractor:
    """Simple running-average background subtractor for fallback mode."""

    var_threshold: int
    _background: np.ndarray | None = None

    def apply(self, frame: np.ndarray, learning_rate: float = -1.0) -> np.ndarray:
        gray = np.asarray(frame, dtype=np.uint8)
        if gray.ndim == 3:
            gray = _cvt_color(gray, COLOR_BGR2GRAY)
        if self._background is None:
            self._background = gray.astype(np.float32)
            return np.zeros_like(gray, dtype=np.uint8)

        alpha = 0.05 if learning_rate < 0 else float(learning_rate)
        alpha = min(max(alpha, 0.0), 1.0)
        self._background = (1.0 - alpha) * self._background + alpha * gray
        delta = np.abs(gray.astype(np.float32) - self._background)
        return np.where(delta > self.var_threshold, 255, 0).astype(np.uint8)


def _missing_cv2(*_args: Any, **_kwargs: Any) -> Any:
    raise RuntimeError(
        "OpenCV is not available in this environment. "
        "Install the optional 'opencv-python-headless' dependency."
    )


def _cvt_color(frame: np.ndarray, code: int) -> np.ndarray:
    if code != COLOR_BGR2GRAY:
        raise RuntimeError(f"Unsupported color conversion code: {code}")
    if frame.ndim == 2:
        return frame.copy()
    if frame.ndim != 3 or frame.shape[2] < 3:
        raise RuntimeError("Expected a BGR image with three channels.")
    gray = 0.114 * frame[:, :, 0] + 0.587 * frame[:, :, 1] + 0.299 * frame[:, :, 2]
    return gray.astype(np.uint8)


def _box_blur(frame: np.ndarray, kernel_size: tuple[int, int]) -> np.ndarray:
    kernel_y, kernel_x = kernel_size
    if kernel_y <= 1 and kernel_x <= 1:
        return frame.copy()
    pad_y = kernel_y // 2
    pad_x = kernel_x // 2
    padded = np.pad(frame, ((pad_y, pad_y), (pad_x, pad_x)), mode="edge")
    blurred = np.empty_like(frame)
    for row in range(frame.shape[0]):
        for col in range(frame.shape[1]):
            window = padded[row : row + kernel_y, col : col + kernel_x]
            blurred[row, col] = window.mean()
    return blurred.astype(frame.dtype)


def _gaussian_blur(frame: np.ndarray, kernel_size: tuple[int, int], _sigma_x: int) -> np.ndarray:
    return _box_blur(frame, kernel_size)


def _absdiff(left: np.ndarray, right: np.ndarray) -> np.ndarray:
    return np.abs(left.astype(np.int16) - right.astype(np.int16)).astype(np.uint8)


def _threshold(
    src: np.ndarray,
    thresh: int,
    maxval: int,
    _threshold_type: int,
) -> tuple[int, np.ndarray]:
    mask = np.where(src > thresh, maxval, 0).astype(np.uint8)
    return thresh, mask


def _dilate(src: np.ndarray, _kernel: Any, iterations: int = 1) -> np.ndarray:
    result = src.copy()
    for _ in range(iterations):
        padded = np.pad(result, 1, mode="edge")
        dilated = np.zeros_like(result)
        for row in range(result.shape[0]):
            for col in range(result.shape[1]):
                window = padded[row : row + 3, col : col + 3]
                dilated[row, col] = window.max()
        result = dilated
    return result


def _find_contours(src: np.ndarray, _mode: int, _method: int) -> tuple[list[np.ndarray], None]:
    visited = np.zeros(src.shape, dtype=bool)
    contours: list[np.ndarray] = []
    rows, cols = src.shape

    for start_row in range(rows):
        for start_col in range(cols):
            if visited[start_row, start_col] or src[start_row, start_col] == 0:
                continue
            queue: deque[tuple[int, int]] = deque([(start_row, start_col)])
            visited[start_row, start_col] = True
            points: list[tuple[int, int]] = []
            while queue:
                row, col = queue.popleft()
                points.append((col, row))
                for next_row in range(max(0, row - 1), min(rows, row + 2)):
                    for next_col in range(max(0, col - 1), min(cols, col + 2)):
                        if visited[next_row, next_col] or src[next_row, next_col] == 0:
                            continue
                        visited[next_row, next_col] = True
                        queue.append((next_row, next_col))
            if points:
                xs = [point[0] for point in points]
                ys = [point[1] for point in points]
                contour = np.array(
                    [
                        [[min(xs), min(ys)]],
                        [[max(xs), min(ys)]],
                        [[max(xs), max(ys)]],
                        [[min(xs), max(ys)]],
                    ],
                    dtype=np.int32,
                )
                contours.append(contour)
    return contours, None


def _contour_area(contour: np.ndarray) -> float:
    points = contour.reshape(-1, 2)
    x = points[:, 0]
    y = points[:, 1]
    return float(0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))))


def _imwrite(path: str, image: np.ndarray) -> bool:
    try:
        with open(path, "wb") as handle:
            if image.ndim == 2:
                header = f"P5\n{image.shape[1]} {image.shape[0]}\n255\n".encode("ascii")
                handle.write(header)
                handle.write(np.asarray(image, dtype=np.uint8).tobytes())
            else:
                if image.ndim != 3 or image.shape[2] < 3:
                    raise ValueError("Expected a 2D or 3-channel image.")
                header = f"P6\n{image.shape[1]} {image.shape[0]}\n255\n".encode("ascii")
                handle.write(header)
                rgb = np.asarray(image[:, :, :3], dtype=np.uint8)[:, :, ::-1]
                handle.write(rgb.tobytes())
        return True
    except OSError:
        return False


def _rectangle(
    image: np.ndarray,
    pt1: tuple[int, int],
    pt2: tuple[int, int],
    color: tuple[int, int, int],
    thickness: int,
) -> np.ndarray:
    x1, y1 = pt1
    x2, y2 = pt2
    x_min, x_max = sorted((max(0, x1), max(0, x2)))
    y_min, y_max = sorted((max(0, y1), max(0, y2)))
    x_max = min(x_max, image.shape[1] - 1)
    y_max = min(y_max, image.shape[0] - 1)
    if x_min > x_max or y_min > y_max:
        return image
    t = max(1, thickness)
    image[y_min : y_min + t, x_min : x_max + 1] = color
    image[y_max - t + 1 : y_max + 1, x_min : x_max + 1] = color
    image[y_min : y_max + 1, x_min : x_min + t] = color
    image[y_min : y_max + 1, x_max - t + 1 : x_max + 1] = color
    return image


def _put_text(
    image: np.ndarray,
    _text: str,
    _org: tuple[int, int],
    _font_face: int,
    _font_scale: float,
    _color: tuple[int, int, int],
    _thickness: int,
) -> np.ndarray:
    return image


def _create_background_subtractor_mog2(
    **kwargs: Any,
) -> Any:
    var_threshold = int(kwargs.get("varThreshold", 16))
    return _FallbackBackgroundSubtractor(var_threshold=var_threshold)


if _cv2 is None:
    cv2 = SimpleNamespace(
        VideoCapture=_FallbackVideoCapture,
        cvtColor=_cvt_color,
        GaussianBlur=_gaussian_blur,
        absdiff=_absdiff,
        threshold=_threshold,
        dilate=_dilate,
        findContours=_find_contours,
        contourArea=_contour_area,
        imwrite=_imwrite,
        rectangle=_rectangle,
        putText=_put_text,
        createBackgroundSubtractorMOG2=_create_background_subtractor_mog2,
        COLOR_BGR2GRAY=COLOR_BGR2GRAY,
        THRESH_BINARY=THRESH_BINARY,
        RETR_EXTERNAL=RETR_EXTERNAL,
        CHAIN_APPROX_SIMPLE=CHAIN_APPROX_SIMPLE,
        FONT_HERSHEY_SIMPLEX=FONT_HERSHEY_SIMPLEX,
    )
else:  # pragma: no cover - exercised when OpenCV is installed.
    cv2 = _cv2


class OpenCvPreviewError(RuntimeError):
    """Raised when OpenCV GUI preview fails."""


def preview_is_available() -> bool:
    return all(hasattr(cv2, attr) for attr in ("imshow", "waitKey", "destroyWindow"))


def preview_show(window_name: str, frame: np.ndarray) -> None:
    if not preview_is_available():
        raise OpenCvPreviewError("OpenCV GUI preview is not available in this environment.")
    try:
        cv2.imshow(window_name, frame)
        cv2.waitKey(1)
    except Exception as exc:  # pragma: no cover - depends on local GUI backend.
        raise OpenCvPreviewError(
            f"OpenCV preview render failed for window {window_name!r}."
        ) from exc


def preview_destroy_window(window_name: str) -> None:
    if not preview_is_available():
        return
    try:
        cv2.destroyWindow(window_name)
    except Exception as exc:  # pragma: no cover - depends on local GUI backend.
        raise OpenCvPreviewError(f"OpenCV failed to close window {window_name!r}.") from exc


def preview_destroy_all_windows() -> None:
    if not preview_is_available():
        return
    try:
        cv2.destroyAllWindows()
    except Exception as exc:  # pragma: no cover - depends on local GUI backend.
        raise OpenCvPreviewError("OpenCV failed to close GUI windows.") from exc
