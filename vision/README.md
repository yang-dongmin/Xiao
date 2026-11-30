# vision (PC 쪽 Python)

XIAO 스트림(또는 노트북 웹캠)을 받아 사람을 탐지하고 방향을 판단한다.

```bash
python3 -m venv .venv && source .venv/bin/activate   # 처음 한 번 (Windows: .venv\Scripts\activate)
pip install -r requirements.txt

python stream_viewer.py                                        # 웹캠으로 테스트
python stream_viewer.py http://<보드IP>:81/stream              # XIAO 스트림
python stream_viewer.py http://<보드IP>:81/stream --rotate 90  # 영상이 누워 있을 때 (90/180/270)
```

- 화면 왼쪽 위에 FPS와 해상도가 표시된다. `q`를 누르면 종료.
- 스트림이 끊기면 2초 뒤 자동으로 다시 연결한다.
- PC와 보드가 **같은 핫스팟**에 연결되어 있어야 한다.
- Mac에서 웹캠 화면이 까맣게 나오면 `python stream_viewer.py 1` (0번이 아이폰 연속성 카메라일 수 있음).

## 사람 탐지 + 방향 (`--detect`)

YOLO(`yolo26n`)로 사람을 찾고, 박스 가운데 x로 left / center / right를 판단한다 (`detector.py`).

```bash
python stream_viewer.py 1 --detect                                   # Mac 웹캠
python stream_viewer.py http://<보드IP>:81/stream --rotate 90 --detect --ros  # 보드 + /vision/detection 발행
```

- 화면에 3등분 선, 사람 박스, `방향 신뢰도` 라벨이 그려진다. 가장 신뢰도 높은 사람이 굵은 박스.
- `--ros`와 같이 쓰면 사람이 보인 프레임마다 `/vision/detection` 발행 (형식: `docs/PRD.md` 5.2절).
- 처음 실행할 때 모델 파일 `yolo26n.pt`(약 5MB)를 자동으로 받는다 (깃 제외).
- 옵션: `--conf 0.5` (최소 신뢰도), `--device mps` (Mac GPU) / `cpu`.
- 설치: `pip install ultralytics` (Mac은 `.venv` 안에서).

## ROS 2로 상태 보내기 (`--ros`)

1초마다 `/camera/status`에 상태를 보낸다. 형식은 `docs/PRD.md` 5.3절.

```bash
python stream_viewer.py http://<보드IP>:81/stream --ros
```

- ROS 2가 없는 PC(Mac)에서는 같은 내용을 **터미널에 출력만** 한다. 코드 수정 없이 양쪽에서 실행된다.
- **ROS 2 PC(WSL2 Ubuntu 24.04)에서 실행할 때** — 가상환경 대신 시스템 Python을 쓴다 (rclpy가 시스템에 설치되어 있기 때문).
  ```bash
  sudo apt install python3-opencv          # 처음 한 번
  source /opt/ros/jazzy/setup.bash
  cd vision
  python3 stream_viewer.py http://<보드IP>:81/stream --ros
  ```
  다른 터미널에서 확인: `ros2 topic echo /camera/status`
- **ROS 2 PC에 YOLO 설치** (`--detect`용, 처음 한 번). GPU용 대용량 파일을 피하려고 CPU 버전 torch를 먼저 깐다.
  ```bash
  pip install --break-system-packages torch torchvision --index-url https://download.pytorch.org/whl/cpu
  pip install --break-system-packages ultralytics
  ```
  `--break-system-packages`는 Ubuntu 24.04가 시스템 Python에 pip 설치를 막기 때문에 붙인다.
  설치 후 OpenCV 버전이 바뀌어 창이 안 뜨면: `pip uninstall --break-system-packages opencv-python` 후 `python3-opencv`(apt)를 쓴다.
- **WSL에서 보드에 ping이 안 닿으면** PowerShell에서 `wsl --shutdown` 후 Ubuntu를 다시 연다 (Wi-Fi를 바꾼 뒤 자주 생김).
