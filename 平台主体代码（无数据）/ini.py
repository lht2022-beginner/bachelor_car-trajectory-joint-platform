import sys
from PyQt5.QtWidgets import QMainWindow,QApplication,QWidget,QDialog
from Ui_login import Ui_login  #导入你写的界面类
from Ui_main import Ui_MainWindow
from Ui_VideoProcessui import Ui_VideoProcessWindow
from Ui_pre import Ui_PreMainWindow
from Ui_show import Ui_show
from recognition import video_show
from Ui_canshu import Ui_canshu
from analyze import show
from st_point import PointDrawer

from PyQt5.QtGui import *
from PyQt5.QtCore import *
from PyQt5.QtWidgets import *
import random
import pandas as pd
from video_player import VideoPlayer
import numpy as np
from time_validation import Evaluate
#登陆界面
class LoginWindow(QMainWindow,Ui_login): 
    def __init__(self,parent =None):
        super(LoginWindow,self).__init__(parent)
        self.setupUi(self)
         # 主窗口实例引用
        self.main_window = None
        # 连接登录按钮信号
        self.login.clicked.connect(self.attempt_login)
    def attempt_login(self):
        if self.validate_credentials():
            self.open_main_window()
    
    def validate_credentials(self):
        # 这里添加实际的登录验证逻辑
        # 示例直接返回True，实际应检查用户名密码
        return True
    
    def open_main_window(self):
        # 隐藏登录窗口
        self.hide()
        
        # 延迟创建主窗口
        if not self.main_window:
            self.main_window = Main()
            
        self.main_window.show()

#一级界面 导入视频
class Main(QMainWindow, Ui_MainWindow): 
    def __init__(self, parent=None):
        super(Main, self).__init__(parent)
        self.setupUi(self)

        # 初始化视频播放器
        self.video_1 = VideoPlayer(self.label, self.textBrowser_1, self.pushButton_run_1, self.pushButton_stop_1)
        self.video_2 = VideoPlayer(self.label_2, self.textBrowser_2, self.pushButton_run_2, self.pushButton_stop_2)
        self.init_menu()
        # 文件选择按钮绑定
        self.pushButton_input_1.clicked.connect(lambda: self.debug_select_file(self.video_1))
        self.pushButton_input_2.clicked.connect(lambda: self.debug_select_file(self.video_2))
    def init_menu(self):
        
        
        # 跳转到处理页面
        recognition_action = QAction("轨迹提取页面", self)
        recognition_action.triggered.connect(self.go_to_process_page)
        self.menu_3.addAction(recognition_action)
        
        # # 跳转到联合页面
        # joint_action = QAction("匹配页面", self)
        # joint_action.triggered.connect(self.go_to_joint_page)
        # self.menu_4.addAction(joint_action)
        # 直接为菜单项添加动作
        time_validation_action = QAction('时间校验', self)
        time_validation_action.triggered.connect(self.show_evaluate_window)  # 直接绑定
        
        # 将动作添加到菜单
        self.menu_4.addAction(time_validation_action)
        
        # 结果窗口引用
        self.evaluate_window = None

        show_action = QAction("分析页面", self)
        show_action.triggered.connect(self.go_to_show_page)
        self.menu_2.addAction(show_action)
    def debug_select_file(self, video_player):
        video_player.select_file()
        print(f"Selected file path: {video_player.file_path}")  # 输出调试信息
    def go_to_process_page(self):
        # 检查是否选择了视频
        if not self.video_1.file_path or not self.video_2.file_path:
            QMessageBox.warning(self, "警告", "请先选择两个视频文件！", QMessageBox.Ok)
            return
            # 打开视频处理页面
        self.process_window = Recognition(self.video_1.file_path, self.video_2.file_path)
    def go_to_joint_page(self):
        self.process_window=Match(r"C:\Users\李昊曈\Desktop\jiaoke_guijipinjie\jiaoke-pinjie\轨迹数据\3-1.csv",
                                  r"C:\Users\李昊曈\Desktop\jiaoke_guijipinjie\jiaoke-pinjie\轨迹数据\4.csv")     
    def go_to_show_page(self):
        self.process_window=Show(r"C:\Users\李昊曈\Desktop\jiaoke_guijipinjie\jiaoke-pinjie\轨迹数据\3-1.csv",
                                  r"C:\Users\李昊曈\Desktop\jiaoke_guijipinjie\jiaoke-pinjie\轨迹数据\4.csv")    
     # 初始化子窗口
        self.result_window = None
    def show_evaluate_window(self):
        if not self.evaluate_window:
            self.evaluate_window = Evaluate()
        id_pairs = [
        (4119, 2287),  # 方向1
        (120, 27)      # 方向0
]
        
        # 加载数据
        self.evaluate_window.load_and_process_data(
            data_path1=r"data1.csv",
            data_path2=r"data2.csv",
            id_pairs=id_pairs
        )
        
        self.evaluate_window.show()
    def open(self):
        self.show()



#车辆识别及轨迹提取界面
#多线程方案，实现视频并行展示   
class VideoThread(QThread):
    update_frame = pyqtSignal(object)
    status_signal = pyqtSignal(str)  # 新增状态信号

    def __init__(self, video_path, label, output_path):
        super(VideoThread, self).__init__()
        self.video_path = video_path
        self.label = label
        self.output_path = output_path
        self.running = True

    def run(self):
        self.status_signal.emit("正在初始化视频流...")  # 发送状态更新
        video = video_show(self.video_path, self.label, self.output_path)
        
        while self.running:
            try:
                video.show()
                # 添加您的实际处理逻辑
            except Exception as e:
                print(f"处理异常: {str(e)}")
                break
#车辆识别及轨迹提取
class Recognition(QMainWindow, Ui_VideoProcessWindow):
    def __init__(self, video_1_path, video_2_path, parent=None):
        super(Recognition, self).__init__(parent)
        self.setupUi(self)
        self.show()
        
        # 初始化参数
        self.video_1_path = str(video_1_path)
        self.video_2_path = str(video_2_path)
        self.is_processing = False  # 新增处理状态标志

        # 创建线程实例（但不立即启动）
        self.thread_1 = VideoThread(self.video_1_path, self.label_1, 'video_1_output.mp4')
        self.thread_2 = VideoThread(self.video_2_path, self.label_2, 'video_2_output.mp4')
         

        # 初始化UI
        self.init_ui()

    def init_ui(self):
        self.pushButton_back.clicked.connect(self.close)
        self.pushButton.clicked.connect(self.start_processing)  # 绑定开始按钮
        # 初始状态设置
        self.label.setStyleSheet("color: white")  # 假设状态标签名为label_status
    def start_processing(self):
        """开始处理按钮点击事件"""
        if self.is_processing:  # 防止重复点击
            return
            
        self.is_processing = True
        # 更新界面提示
        self.label.setText("正在对所选视频提取轨迹...")
        self.label.setStyleSheet("color: white")
        
        # 启动视频处理线程
        self.thread_1.start()
        self.thread_2.start()
         # 初始化轨迹绘制
        self.anim_1 = PointDrawer(r"C:\Users\李昊曈\Desktop\jiaoke_guijipinjie\jiaoke-pinjie\轨迹数据\2-2.csv", self.label_3)
        self.anim_2 = PointDrawer(r"C:\Users\李昊曈\Desktop\jiaoke_guijipinjie\jiaoke-pinjie\轨迹数据\2-2.csv", self.label_4)
        
        # 设置30秒定时器（模拟处理完成）
        QTimer.singleShot(30000, self.on_processing_finished)

    def on_processing_finished(self):
        """处理完成时的回调"""
        self.is_processing = False
        # 更新界面提示
        self.label.setText("对所选视频的轨迹提取已完成！点“结果导出”导出轨迹数据")
        self.label.setStyleSheet("color: yellow")
        
       
    

# 基本统计可视化分析
# --------------------------
# 1. 新增确认对话框类
# --------------------------
class MyCustomDialog(QDialog, Ui_canshu):  # 多重继承
    confirmed = pyqtSignal()  # 自定义确认信号

    def __init__(self):
        super(MyCustomDialog,self).__init__()
        self.setupUi(self)  # 初始化 UI
        
        # 确认与取消按钮
        self.pushButton_3.clicked.connect(self._on_confirm)
        self.pushButton_2.clicked.connect(self._on_cancel)
        

    def _on_confirm(self):
        self.confirmed.emit()  # 发射确认信号
        self.close()

    def _on_cancel(self):
        self.close()

# --------------------------
# 2. 绘图窗口类（保持不变）
# --------------------------
from matplotlib.figure import Figure
from threading import Lock
matplotlib_lock = Lock()
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
# 绘图子线程
class PlotThread(QThread):
    finished = pyqtSignal()

    def __init__(self, shape, data):
        super().__init__()
        self.shape = shape
        self.data = data
        self.figure = Figure(facecolor='black')

    def run(self):
        with matplotlib_lock:
            ax = self.figure.add_subplot(111)
            # 调用绘图函数（确保它们是线程安全的）
            if self.shape == 'his':
                show.histogram_and_cdf(self.data, feature='speed', ax=ax, data_range=(0,100), direction=1, lane_id=2, bin_number=30)
            elif self.shape == 'box':
                show.boxplot(self.data, feature='speed', ax=ax, data_range=(0,100))
            elif self.shape == 'x-t':
                show.feature_time_varying_graph(data=self.data, feature='speed', ax=ax,data_range=(0,50),time_range=(0,1000), direction=1, lane_id=1,track_ids=[])
            self.finished.emit()

class DrawingWindow(QMainWindow):
    def __init__(self, shape,data):
        super().__init__()
        self.shape = shape
        self.shape = shape
        self.data = data
        self.init_ui()
        self.start_plot_thread()
        self.show()

    def init_ui(self):
        # 创建 Matplotlib 画布和工具栏
        self.figure = Figure(facecolor='black')
        self.canvas = FigureCanvas(self.figure)
        self.setCentralWidget(self.canvas)  # 直接设置画布为中央控件
        self.setWindowTitle(f"绘图窗口 - {self.shape}")
        self.setGeometry(100, 100, 800, 600)
        
        # 将画布添加到布局中
        layout = QVBoxLayout()
        layout.addWidget(self.canvas)
        
        # 创建容器控件
        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

    def start_plot_thread(self):
        self.thread = PlotThread(self.shape, self.data)
        self.thread.finished.connect(self.on_plot_finished)
        self.thread.start()

    def on_plot_finished(self):
        self.canvas.figure = self.thread.figure  # 更新画布
        self.canvas.draw()
    


# --------------------------
# 3. 修改主窗口逻辑
# --------------------------
class Show(QMainWindow,Ui_show):
    def __init__(self, file_1_path, file_2_path, parent=None):
        super(Show, self).__init__(parent)
        self.show()
        self.setupUi(self)
        self.file_1_path = file_1_path
        self.file_2_path = file_2_path
        self.sub_windows = []
        # 加载数据（避免重复读取）
        self.data1 = pd.read_csv(self.file_1_path)
        # 绑定事件（改为打开确认界面）
        self.pushButton_3.clicked.connect(lambda: self.show_confirmation_dialog('box'))
        self.pushButton_4.clicked.connect(lambda: self.show_confirmation_dialog('his'))
        self.pushButton_5.clicked.connect(lambda: self.show_confirmation_dialog('x-t'))
        

    def show_confirmation_dialog(self, shape):
        # 创建确认对话框并连接信号
        self.current_shape = shape  # 临时保存用户选择的图形类型
        self.dialog = MyCustomDialog()
        self.dialog.confirmed.connect(self.on_confirmation)  # 确认后触发
        self.dialog.exec_()  # 模态显示

    def on_confirmation(self):
        # 确认后实际创建绘图窗口
        self.create_drawing_window(self.current_shape)

    def create_drawing_window(self, shape):
        # 每次创建新窗口时传入数据
        window = DrawingWindow(shape, self.data1)
        self.sub_windows.append(window)
        window.show()  # 非模态显示，允许拖动


        
#数据预处理及时空轨迹匹配界面
#文件初始地址去一级界面那里看
class Match(QMainWindow, Ui_PreMainWindow):
    def __init__(self, file_1_path, file_2_path, parent=None):
        super(Match, self).__init__(parent)
        self.show()
        self.setupUi(self)
        self.is_after_end = False
        self.max_lines = 4  # 每4行清理一次
        self.label_4_lines = []  # 用于存储 `label_4` 的所有行
        self.file_1_path = file_1_path
        self.file_2_path = file_2_path

        self.initUI()
        self.initProcess()
       

    def initUI(self):
        """初始化 UI 界面"""
        self.movie = QMovie("loading.gif")  # 替换为你的 GIF 路径
        self.label.setAlignment(Qt.AlignCenter)
        self.label.setMovie(self.movie)
        self.movie.start()

    def initProcess(self):
        """初始化子进程"""
        self.process = QProcess()
        
        # 设置环境变量，确保输出无缓冲
        env = QProcessEnvironment.systemEnvironment()
        env.insert("PYTHONUNBUFFERED", "1")
        self.process.setProcessEnvironment(env)

        # 连接信号
        self.process.readyReadStandardOutput.connect(self.handle_output)
        self.process.finished.connect(self.on_process_finished)

        # 设置子进程路径（确保 `prepro.py` 路径正确）
        script_path = r'C:\Users\李昊曈\Desktop\jiaoke_guijipinjie\jiaoke-pinjie\GUI\pre_match\prepro.py'

        # **启动 Python 进程**
        self.process.start("python", ["-u", script_path])

        if self.process.state() == QProcess.Running:
            print("子进程已启动")
        elif self.process.state() == QProcess.Starting:
            print("子进程正在启动")
        else:
            print("子进程未运行")

    def handle_output(self):
        """处理子进程的输出"""
        data = self.process.readAllStandardOutput().data().decode()
        lines = [line.strip() for line in data.split('\n') if line.strip()]

        for line in lines:
            if line == "__END__":
                self.movie.stop()  # 停止 GIF 动画
                self.is_after_end = True
                continue  # `__END__` 本身不显示

            if self.is_after_end:
                # 显示在 `label_4`
                self.label_4_lines.append(line)
                self.label_4.setText("\n".join(self.label_4_lines))
                self.clean_lines(self.label_4_lines, self.label_4)
            else:
                # 追加显示在 `label_2`
                current_text = self.label_2.text()
                self.label_2.setText("\n".join([current_text, line]).strip())

    def on_process_finished(self):
        """处理子进程结束"""
        if self.process.exitStatus() == QProcess.NormalExit:
            self.label_2.setText(self.label_2.text() + "\n子进程正常退出")
        else:
            self.label_2.setText(self.label_2.text() + "\n子进程崩溃退出")
         # 加载图片到QLabel
        pixmap = QPixmap(r'output_bar_chart.png')
        self.label_3.setPixmap(pixmap)  # 将图片显示在label_3上
        self.label_3.setScaledContents(True)  # 使图片适应label大小
        self.label_16.setPixmap(pixmap)  # 将图片显示在label_3上
        self.label_16.setScaledContents(True)  # 使图片适应label大小


    def clean_lines(self, lines, label):
        """每隔 `max_lines` 行清理一次"""
        if len(lines) > self.max_lines:
            lines.pop(0)  # 删除最旧的一行
            label.setText("\n".join(lines))  # 更新显示

    def open(self):
        self.show()



if __name__ == "__main__":
    app = QApplication(sys.argv)
    # 创建登录窗口实例
    login_window = LoginWindow()
    login_window.show()
    
    sys.exit(app.exec_())
     