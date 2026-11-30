"""사람 탐지 + 방향 판단.

① YOLO(모델)가 사진에서 사람 박스를 찾고
② 박스 가운데 x 좌표로 left / center / right를 정한다 (단순 규칙, AI 아님).

결과 형식은 docs/PRD.md 5.2절 (/vision/detection).
"""
import cv2

PERSON = 0             # YOLO(COCO) 클래스 번호 0 = person
LEFT_EDGE = 1 / 3      # x < 0.33 → left
RIGHT_EDGE = 2 / 3     # x > 0.67 → right
COLORS = {"left": (255, 160, 40), "center": (60, 220, 60), "right": (40, 140, 255)}  # BGR


def direction_of(x):
    """x: 박스 가운데를 화면 너비로 나눈 값 (0~1)."""
    if x < LEFT_EDGE:
        return "left"
    if x > RIGHT_EDGE:
        return "right"
    return "center"


class PersonDetector:
    def __init__(self, model="yolo26n.pt", conf=0.5, device=None):
        # ultralytics는 --detect를 쓸 때만 필요하므로 여기서 불러온다
        from ultralytics import YOLO
        self.model = YOLO(model)  # 처음 실행 시 모델 파일(약 5MB)을 자동으로 받는다
        self.conf = conf
        self.device = device      # None=자동, "cpu", "mps"(맥 GPU), "cuda"

    def detect(self, frame):
        """사람 목록을 신뢰도 높은 순으로 돌려준다."""
        h, w = frame.shape[:2]
        result = self.model(frame, classes=[PERSON], conf=self.conf,
                            device=self.device, verbose=False)[0]
        people = []
        for (x1, y1, x2, y2), c in zip(result.boxes.xyxy.tolist(),
                                       result.boxes.conf.tolist()):
            x = (x1 + x2) / 2 / w   # 박스 가운데 x (0~1)
            y = (y1 + y2) / 2 / h   # 박스 가운데 y (0~1)
            people.append({
                "object": "person",
                "confidence": round(c, 2),
                "x": round(x, 3),
                "y": round(y, 3),
                "direction": direction_of(x),
                "box": (int(x1), int(y1), int(x2), int(y2)),
            })
        people.sort(key=lambda p: p["confidence"], reverse=True)
        return people

    @staticmethod
    def draw(frame, people):
        """화면을 세로로 3등분하는 선과 사람 박스 · 방향을 그린다."""
        h, w = frame.shape[:2]
        for edge in (LEFT_EDGE, RIGHT_EDGE):
            cv2.line(frame, (int(w * edge), 0), (int(w * edge), h), (200, 200, 200), 1)
        for i, p in enumerate(people):
            x1, y1, x2, y2 = p["box"]
            color = COLORS[p["direction"]]
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3 if i == 0 else 1)
            label = f'{p["direction"]} {p["confidence"]:.2f}'
            ty = max(y1 - 8, 50)  # 왼쪽 위 FPS 글자와 겹치지 않게
            cv2.putText(frame, label, (x1 + 2, ty), cv2.FONT_HERSHEY_SIMPLEX,
                        0.6, (0, 0, 0), 4, cv2.LINE_AA)
            cv2.putText(frame, label, (x1 + 2, ty), cv2.FONT_HERSHEY_SIMPLEX,
                        0.6, color, 2, cv2.LINE_AA)


def to_message(person):
    """/vision/detection으로 보낼 내용 (화면 좌표 box는 빼고 0~1 값만)."""
    return {k: person[k] for k in ("object", "confidence", "x", "y", "direction")}
