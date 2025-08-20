import cv2
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QImage, QPixmap
import numpy as np
from PyQt5.QtWidgets import QMessageBox, QStyle, QFileDialog

class VideoPlayer:
    def __init__(self, label, text_browser, run_button, stop_button):
        # 视频相关属性
        self.label = label
        self.text_browser = text_browser
        self.run_button = run_button
        self.stop_button = stop_button
        self.timer = QTimer()
        self.cap = cv2.VideoCapture()
        self.file_path = None
        self.is_playing = False

        # 初始化按钮
        self.run_button.setIcon(self.run_button.style().standardIcon(QStyle.SP_MediaPlay))
        self.stop_button.setIcon(self.stop_button.style().standardIcon(QStyle.SP_MediaStop))
        self.run_button.setEnabled(False)
        self.stop_button.setEnabled(False)

        # 信号槽
        self.run_button.clicked.connect(self.play_or_pause)
        self.stop_button.clicked.connect(self.stop)
        self.timer.timeout.connect(self.update_frame)

    def select_file(self):
        video_types = ['.mp4', '.mkv', '.MOV', '.avi']
        img_types = ['.bmp', '.jpg', '.png', '.gif']
        path = QFileDialog.getOpenFileName()[0].lower()
        self.file_path = path
        self.text_browser.setText(path)

        if any(path.endswith(ext) for ext in video_types):
            self.is_playing = False
            self.run_button.setEnabled(True)
        elif any(path.endswith(ext) for ext in img_types):
            pixmap = QPixmap(path)
            self.label.setAlignment(Qt.AlignCenter)
            self.label.setPixmap(pixmap)
        else:
            QMessageBox.information(None, '警告', '不支持该格式文件', QMessageBox.Ok)

    def play_or_pause(self):
        if not self.is_playing:
            if not self.cap.isOpened():
                self.cap.open(self.file_path)
            self.timer.start(30)
            self.is_playing = True
        else:
            self.timer.stop()
            self.is_playing = False
        self.update_button_icon()

    def stop(self):
        self.timer.stop()
        self.cap.release()
        self.is_playing = False
        self.run_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.update_button_icon()

    def update_frame(self):
        ret, frame = self.cap.read()
        if ret:
            #在标签中显示图像
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            rgb_frame = np.ascontiguousarray(rgb_frame)  # 确保数据连续
            height, width, _ = rgb_frame.shape
            qimage = QImage(rgb_frame, width, height, QImage.Format_RGB888)
            pixmap = QPixmap.fromImage(qimage)
            qimage = QImage(rgb_frame, width, height, QImage.Format_RGB888)
            # 计算缩放后的尺寸，保持宽高比
            target_width = self.label.width()
            target_height = self.label.height()
            scaled_pixmap = pixmap.scaled(
                    target_width, 
                    target_height, 
                    Qt.KeepAspectRatio, 
                    Qt.SmoothTransformation  # 启用平滑变换
                )

            self.label.setAlignment(Qt.AlignCenter)
            self.label.setPixmap(scaled_pixmap)

    def update_button_icon(self):   #暂停/播放按钮切换
        icon = QStyle.SP_MediaPause if self.is_playing else QStyle.SP_MediaPlay
        self.run_button.setIcon(self.run_button.style().standardIcon(icon))

class Video_Show:
    def __init__(self, label, file_path, run_button, stop_button):
        # 视频相关属性
        self.label = label
        self.file_path=file_path
        self.run_button = run_button
        self.stop_button = stop_button
        self.timer = QTimer()
        self.cap = cv2.VideoCapture()
        self.is_playing = False

        # 初始化按钮
        self.run_button.setIcon(self.run_button.style().standardIcon(QStyle.SP_MediaPlay))
        self.stop_button.setIcon(self.stop_button.style().standardIcon(QStyle.SP_MediaStop))
        self.run_button.setEnabled(False)
        self.stop_button.setEnabled(False)

        # 信号槽
        self.run_button.clicked.connect(self.play_or_pause)
        self.stop_button.clicked.connect(self.stop)
        self.timer.timeout.connect(self.update_frame)
        video_types = ['.mp4', '.mkv', '.MOV', '.avi']
        img_types = ['.bmp', '.jpg', '.png', '.gif']
        print('输入',self.file_path)
        if any(self.file_path.endswith(ext) for ext in video_types):
            self.is_playing = False
            self.run_button.setEnabled(True)
        elif any(self.file_path.endswith(ext) for ext in img_types):
            pixmap = QPixmap(self.file_path)
            ratio = max(pixmap.width() / self.label.width(), pixmap.height() / self.label.height())
            pixmap.setDevicePixelRatio(ratio)
            self.label.setAlignment(Qt.AlignCenter)
            self.label.setPixmap(pixmap)
        else:
            QMessageBox.information(None, '警告', '不支持该格式文件', QMessageBox.Ok)

    def play_or_pause(self):
        if not self.is_playing:
            if not self.cap.isOpened():
                self.cap.open(self.file_path)
            self.timer.start(30)
            self.is_playing = True
        else:
            self.timer.stop()
            self.is_playing = False
        self.update_button_icon()

    def stop(self):
        self.timer.stop()
        self.cap.release()
        self.is_playing = False
        self.run_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.update_button_icon()

    def update_frame(self):
        ret, frame = self.cap.read()
        if ret:
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            rgb_frame = np.ascontiguousarray(rgb_frame)  # 确保数据连续
            height, width, _ = rgb_frame.shape
            qimage = QImage(rgb_frame, width, height, QImage.Format_RGB888)
            pixmap = QPixmap.fromImage(qimage)
            qimage = QImage(rgb_frame, width, height, QImage.Format_RGB888)
            # 计算缩放后的尺寸，保持宽高比
            target_width = self.label.width()
            target_height = self.label.height()
            scaled_pixmap = pixmap.scaled(
                    target_width, 
                    target_height, 
                    Qt.KeepAspectRatio, 
                    Qt.SmoothTransformation  # 启用平滑变换
                )

            self.label.setAlignment(Qt.AlignCenter)
            self.label.setPixmap(scaled_pixmap)
    def update_button_icon(self):
        icon = QStyle.SP_MediaPause if self.is_playing else QStyle.SP_MediaPlay
        self.run_button.setIcon(self.run_button.style().standardIcon(icon))