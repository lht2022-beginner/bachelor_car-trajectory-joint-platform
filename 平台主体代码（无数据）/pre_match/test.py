from PyQt5.QtCore import QPropertyAnimation, QPoint
from PyQt5.QtWidgets import QLabel, QVBoxLayout, QWidget
from PyQt5.QtGui import *
from PyQt5.QtCore import *
from PyQt5.QtWidgets import *
import sys

class ProcessViewer(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()
        self.is_after_end=False
        self.initProcess()

    def initProcess(self):
        # 创建进程对象
        self.process = QProcess()

        # 设置环境变量确保输出无缓冲
        env = QProcessEnvironment.systemEnvironment()
        env.insert("PYTHONUNBUFFERED", "1")
        self.process.setProcessEnvironment(env)

        # 连接信号
        self.process.readyReadStandardOutput.connect(self.handle_output)
        self.process.finished.connect(self.on_process_finished)
        self.process.finished.connect(self.process_finished)
            # 设置子进程路径（确保 `prepro.py` 路径正确）
        script_path = r'C:\Users\李昊曈\Desktop\jiaoke_guijipinjie\jiaoke-pinjie\GUI\pre_match\prepro_2.py'  # 替换为 `prepro.py` 的**绝对路径**
        
        # **在 CMD 窗口中运行**
        command = f'cmd /k python -u "{script_path}"'
        self.process.start(command)

        # 启动子进程（示例使用python自身作为测试）
        self.process.start("python", ["-u", "prepro.py"])
        if self.process.state() == QProcess.Running:
            print("子进程已启动")
        elif self.process.state() == QProcess.Starting:
            print("子进程正在启动")
        else:
            print("子进程未运行")

    def initUI(self):
        # 窗口设置
        self.setWindowTitle('进程输出监控')
        self.setGeometry(300, 300, 400, 300)

        # 布局设置
        layout = QVBoxLayout()

        # 创建 QLabel 用于显示文本
        self.label_2 = QLabel(self)
        self.label_2.setText("等待进程输出...")
        self.label_2.setStyleSheet("font-size: 16px;")
        layout.addWidget(self.label_2)
        self.label_3 = QLabel(self)
        self.label_3.setText("特殊输出区域")
        self.label_3.setStyleSheet("font-size: 16px; color: blue;")  # 让特殊输出更明显
        layout.addWidget(self.label_3)

        # 启动布局
        self.setLayout(layout)

    def handle_output(self):
        data = self.process.readAllStandardOutput().data().decode()
        lines = [line.strip() for line in data.split('\n') if line.strip()]
        for line in lines:
            if line=='__END__':
                self.is_after_end = True
            if self.is_after_end:
                current_text = self.label_3.text()  
                self.label_3.setText(current_text + "\n" + line)
                # 触发向上滚动动画
                self.scroll_text_animation()
            else:
                current_text = self.label_2.text()  
                self.label_2.setText(current_text + "\n" + line)

    def scroll_text_animation(self):
        """ 上下滚动动画 """
        animation = QPropertyAnimation(self.label_2, b"pos")
        animation.setDuration(500)  # 滚动持续时间（毫秒）
        
        start_pos = self.label_2.pos()  # 获取当前 QLabel 位置
        end_pos = start_pos + QPoint(0, -20)  # 向上移动 20px

        animation.setStartValue(start_pos)
        animation.setEndValue(end_pos)
        animation.start()

    def process_finished(self):
        current_text = self.label_2.text()  
        self.label_2.setText(current_text+"\n进程已结束")
    def on_process_finished(self):
            if self.process.exitStatus() == QProcess.NormalExit:
                current_text = self.label_2.text()  
                self.label_2.append(current_text + "\n" + "子进程正常退出")
            else:
                current_text = self.label_2.text()  
                self.label_2.append(current_text + "\n" + "子进程崩溃退出")
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ProcessViewer()
    window.show()
    sys.exit(app.exec_())