import cv2
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QImage, QPixmap
import numpy as np
import sys
from PyQt5.QtWidgets import QMessageBox, QStyle, QFileDialog
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtWidgets import QApplication, QMainWindow, QLabel, QPushButton, QVBoxLayout, QWidget
from Ui_pipei import Ui_pipei
import cv2
import numpy as np
from PyQt5.QtCore import QThread, pyqtSignal, QMutex, Qt, QWaitCondition,QSize
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtWidgets import QLabel
class VideoThread(QThread):
    frame_ready = pyqtSignal(QPixmap)  # 帧准备信号
    error_occurred = pyqtSignal(str)   # 错误信号
    video_finished = pyqtSignal()      # 新增：视频播放完成信号

    def __init__(self, video_path="", display_label=None, parent=None):
        super().__init__(parent)
        self.mutex = QMutex()
        self.condition = QWaitCondition()
        
        # 视频相关属性
        self.video_path = video_path
        self.cap = cv2.VideoCapture()
        self._is_running = False
        
        # 显示相关属性
        self.display_label = display_label
        self.label_size = QSize(1061, 521)  # 默认标签尺寸
        
        # 自动连接尺寸变化信号
        if isinstance(display_label, QLabel):
            display_label.destroyed.connect(self.handle_label_destroyed)

    def set_video_path(self, path):
        self.mutex.lock()
        self.video_path = path
        self.mutex.unlock()

    def bind_display_label(self, label):
        self.mutex.lock()
        self.display_label = label
        if label:
            self.label_size = label.size()
            label.destroyed.connect(self.handle_label_destroyed)
        self.mutex.unlock()


    def run(self):
        self.mutex.lock()
        if not self.cap.open(self.video_path):
            self.error_occurred.emit("无法打开视频文件")
            self.mutex.unlock()
            return

        self._is_running = True
        self.mutex.unlock()

        while self._is_running:
            self.mutex.lock()
            ret, frame = self.cap.read()
            if not ret:
                self._is_running = False
                self.mutex.unlock()
                self.video_finished.emit()  # 发射播放完成信号
                break

            # 处理并发送帧
            pixmap = self.process_frame(frame)
            self.frame_ready.emit(pixmap)
            
            # 控制播放速度（约30fps）
            self.condition.wait(self.mutex, 33)
            self.mutex.unlock()

        self.cap.release()

    def process_frame(self, frame):
        # 颜色空间转换
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        # 根据标签尺寸缩放
        h, w = rgb_frame.shape[:2]
        target_size = self.label_size
        if target_size.width() > 0 and target_size.height() > 0:
            scaled_h = target_size.height()
            scaled_w = int(w * (scaled_h / h))
            if scaled_w > target_size.width():
                scaled_w = target_size.width()
                scaled_h = int(h * (scaled_w / w))
            rgb_frame = cv2.resize(rgb_frame, (scaled_w, scaled_h))

        # 生成QPixmap
        h, w, ch = rgb_frame.shape
        bytes_per_line = ch * w
        q_img = QImage(rgb_frame.data, w, h, bytes_per_line, QImage.Format_RGB888)
        return QPixmap.fromImage(q_img)

    def stop(self):
        self.mutex.lock()
        self._is_running = False
        self.condition.wakeAll()
        self.mutex.unlock()
        self.wait()

    def handle_label_destroyed(self):
        self.mutex.lock()
        self.display_label = None
        self.mutex.unlock()

    def update_label_size(self, size):
        self.mutex.lock()
        self.label_size = size
        self.mutex.unlock()


class Pipei(QMainWindow, Ui_pipei):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.video_label = self.label
        self.pushButton_10.hide()
        self.pushButton_11.hide()
        self.pushButton_12.hide()
        self.pushButton_11.clicked.connect(self.on_continue_play)  # 新增：连接点击信号
        self.videos = [
            r'C:\Users\李昊曈\Desktop\jiaoke_guijipinjie\jiaoke-pinjie\GUI\video1.mp4',
            r"C:\Users\李昊曈\Desktop\jiaoke_guijipinjie\jiaoke-pinjie\GUI\video2.mp4",
            r'C:\Users\李昊曈\Desktop\jiaoke_guijipinjie\jiaoke-pinjie\GUI\video3.mp4'
        ]
        self.current_video = 0
        self.current_thread = None  # 添加当前线程引用
        self.start_playback(self.current_video)

    def start_playback(self, video_index):
        """安全启动视频播放"""
        if self.current_thread and self.current_thread.isRunning():
            self.current_thread.stop()
            self.current_thread.wait()

        if video_index >= len(self.videos):
            return

        try:
            self.current_thread = VideoThread(
                video_path=self.videos[video_index],
                display_label=self.label
            )
            
            self.current_thread.frame_ready.connect(self.label.setPixmap)
            self.current_thread.error_occurred.connect(self.show_error)
            self.current_thread.video_finished.connect(self.play_next_video)
            
            self.label.resizeEvent = lambda event: self.current_thread.update_label_size(event.size())
            self.current_thread.start()

        except Exception as e:
            print(f"播放器初始化失败: {str(e)}")

    def play_next_video(self):
        """修改后的播放控制逻辑"""
        self.current_video += 1
        
        # 当播放完第二个视频时（索引1+1=2）
        if self.current_video == 2:
            self.pushButton_11.show()  # 显示继续按钮
            self.pushButton_10.show()  # 显示继续按钮
            self.pushButton_12.show()  # 显示继续按钮
            return  # 停止自动播放
            
        if self.current_video < len(self.videos):
            self.start_playback(self.current_video)
        else:
            QMessageBox.information(self, "提示", "所有视频播放完毕")
    def show_error(self, msg):
        """显示错误信息"""
        QMessageBox.critical(self, "错误", msg)

    def closeEvent(self, event):
        """窗口关闭时确保线程停止"""
        if self.current_thread and self.current_thread.isRunning():
            self.current_thread.stop()
            self.current_thread.wait()
        event.accept()
   
    def on_continue_play(self):
        """新增：继续播放的按钮点击处理"""
        self.pushButton_11.hide()  # 隐藏按钮
        self.pushButton_10.hide()  # 隐藏按钮
        self.pushButton_12.hide()  # 隐藏按钮
        if self.current_video < len(self.videos):
            self.start_playback(self.current_video)  # 继续播放当前索引的视频


if __name__ == "__main__":
    app = QApplication(sys.argv)
    player = Pipei()
    player.show()
    sys.exit(app.exec_())