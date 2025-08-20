from collections import defaultdict
import cv2
import numpy as np
from PyQt5.QtCore import QTimer, Qt
from ultralytics import YOLO
from PyQt5.QtGui import QImage, QPixmap

class video_show:
    def __init__(self,file_path,draw_label,output_path):
        self.file_path=file_path
        self.draw_label=draw_label
        self.output_path=output_path
        self.show()
    def compute_color_for_labels(self,label):
        """Generate a color based on the label."""
        np.random.seed(int(label))
        color=[int(x) for x in np.random.randint(0, 255, size=3)]
        return tuple(color)

    def show(self):
        # Load YOLOv8 model
        model = YOLO(r"best.pt")
        names = model.model.names
        # Open video file
        #video_path = 'data/2_ffmpeg_cut2.mp4'
        cap = cv2.VideoCapture(self.file_path)
        assert cap.isOpened(), "Error reading video file"
        frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = cap.get(cv2.CAP_PROP_FPS)

        # Define the codec and create VideoWriter object
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(self.output_path, fourcc, fps, (frame_width, frame_height))

        # Store the track history
        track_history = defaultdict(lambda: [])

       


        while cap.isOpened():
            success, frame = cap.read()

            if success:
                # Run YOLOv8 tracking
                results = model.track(frame, classes=[3,4,5,8], persist=True, show=False)  # Only track cars (class 2)
                annotated_frame = frame.copy()
                

                # Process the results
                for result in results:
                    if result.boxes is not None:  # Check if boxes are not None
                        boxes = result.boxes.cpu().numpy()
                        ids = result.boxes.id.cpu().numpy() if result.boxes.id is not None else None
                        for i, box in enumerate(boxes):
                            x1, y1, x2, y2 = map(int, box.xyxy[0])  # Extract coordinates from Boxes object
                            cls = int(box.cls)
                            conf = box.conf.item()  # Convert numpy array to scalar

                            # Filter out only 'car' detections (assuming car class index is 2)
                            if cls ==3 or cls ==4 or cls ==5 or cls==8:
                                if conf >= 0.1:  # Adjust the confidence threshold as needed
                                    track_id = ids[i] if ids is not None else -1
                                    track_history[track_id].append((x1, y1, x2, y2))

                                    # Draw the bounding box and track ID
                                    color = self.compute_color_for_labels(track_id)
                                    label = f'{names[cls]} {conf:.2f}'
                                    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
                                    cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 2)
                                    cv2.putText(annotated_frame, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

                                    # Draw the track history
                                    if track_id != -1:
                                        for j in range(1, len(track_history[track_id])):
                                            if track_history[track_id][j - 1] is None or track_history[track_id][j] is None:
                                                continue
                                            thickness = int(np.sqrt(64 / float(j + 1)) * 1.5)
                                            cv2.line(annotated_frame, track_history[track_id][j - 1][:2], track_history[track_id][j][:2], color, thickness=10)

                # Display the annotated frame
                rgb_frame = cv2.cvtColor(annotated_frame, cv2.COLOR_BGR2RGB)
                height, width = rgb_frame.shape[:2]
                qimage = QImage(rgb_frame, width, height, QImage.Format_RGB888)
                pixmap = QPixmap.fromImage(qimage)
                # 计算缩放后的尺寸，保持宽高比
                target_width = self.draw_label.width()
                target_height = self.draw_label.height()
                scaled_pixmap = pixmap.scaled(
                    target_width, 
                    target_height, 
                    Qt.KeepAspectRatio, 
                    Qt.SmoothTransformation  # 启用平滑变换
                )

                self.draw_label.setAlignment(Qt.AlignCenter)
                self.draw_label.setPixmap(scaled_pixmap)
                # Write the annotated frame to the output video
                out.write(annotated_frame)

                # Break the loop if 'q' is pressed
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
            else:
                break
        cap.release()
        out.release()
        cv2.destroyAllWindows()
       

