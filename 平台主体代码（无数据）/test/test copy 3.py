
import random
import numpy as np
from PyQt5.QtWidgets import (QApplication, QMainWindow, QLabel, 
                            QWidget, QVBoxLayout)

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import sys
from PyQt5.QtWidgets import QMainWindow,QApplication,QWidget,QDialog
import numpy as np
import pandas as pd
from PyQt5.QtWidgets import QApplication, QMainWindow, QLabel, QVBoxLayout, QWidget
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas 
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from PyQt5.QtGui import *
from PyQt5.QtCore import *
from  Ui_idcanshu import Ui_idcanshu
from Ui_tv import Ui_tv
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False
import sys
import numpy as np
from PyQt5.QtWidgets import (QApplication, QMainWindow, QLabel, 
                            QWidget, QVBoxLayout)
import matplotlib
import matplotlib.pyplot as plt

class MyMainWindow(QMainWindow):
    def __init__(self, over_rate, s1, s2, id_list1, id_list2):
        super().__init__()
        self.fig1 = Figure(figsize=(9, 3), facecolor='black')  # 提前创建Figure对象
        self.fig2 = Figure(figsize=(9, 3), facecolor='black')
        self.over_rate = over_rate
        self.s1 = s1
        self.s2 = s2
        self.id_list1 = id_list1
        self.id_list2 = id_list2
        self.setup_ui()
        # 修改1/3：创建定时器（120秒）
        self.stop_timer = QTimer()
        self.stop_timer.setSingleShot(True)
        self.stop_timer.timeout.connect(self.stop_animation)  # 修改回调方法
        self.setup_animations()
        
    def setup_ui(self):
        # 保持不变...
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        self.ui = type('', (), {})()
         
        # 创建画布并关联Figure对象
        self.canvas1 = FigureCanvas(self.fig1)  # 第一个画布
        self.canvas2 = FigureCanvas(self.fig2)  # 第二个画布
        
        # 设置样式（替代原QLabel的样式设置）
        for canvas in [self.canvas1, self.canvas2]:
            canvas.setMinimumSize(900, 300)
            canvas.setStyleSheet("background-color: transparent;")  # 透明背景
            layout.addWidget(canvas)

    def setup_animations(self):
        # 保持原有动画配置不变，仅修改数据来源...
        # 第一个动画
        self.ax1 = self.fig1.add_subplot(111)  # 替代原plt.subplots()
        self.ax1.patch.set_facecolor('black')
        self.line1, = self.ax1.plot([], [], color='red',linestyle='-',zorder=3,animated=True)
        # ...其他样式设置保持不变...
        self.ax1.set_xlim(-1000, 1000)  # 设置轴的范围
        self.ax1.set_ylim(-5, 51)  # 设置轴的范围
        xticks = list(range(-1000, 1001, 50))
        self.ax1.set_xticks(xticks)
        self.ax1.tick_params(axis='x', which='major', labelsize=7, labelrotation=90)  # 将x轴的主要刻度标签旋转45度
        self.ax1.set_xlabel('所选时间校验值（单位：10秒）', color='white')
        self.ax1.set_ylabel('速度平均校验误差（单位：米/秒）', color='white')
        self.ax1.set_title('速度平均误差随时间校验值变化曲线', color='white')

        self.ax1.grid(color='lightgrey', linestyle='-', linewidth=0.2, axis='both', which='major')

        for spine in self.ax1.spines.values():
            spine.set_edgecolor('white')  # 设置边框颜色为白色
        self.ax1.tick_params(colors='white')  # 设置刻度颜色为白色
        self.ax1.xaxis.label.set_color('white')  # 设置x轴标签颜色为白色
        self.ax1.yaxis.label.set_color('white')  # 设置y轴标签颜色为白色
        self.ax1.spines['right'].set_visible(False)
        self.ax1.spines['top'].set_visible(False)
        # 第二个动画
        self.ax2 = self.fig2.add_subplot(111)  # 替代原plt.subplots()
        self.ax2.patch.set_facecolor('black')
        self.ax2.plot(self.s1['time1'], self.s1['speed'], 'b-', label=f'速度序列1(ID={self.id_list1[0]})')
        # ...其他样式设置保持不变...
        time_start = s2['time1'].min()
        time_end = max(s1['time1'].max(), s2['time1'].max() + 2000)
        speed_end = max(s1['speed'].max(), s2['speed'].max()) * 1.1

        self.ax2.set_xlim(time_start, time_end)
        self.ax2.set_ylim(0, speed_end)  # y轴范围设置为数据最大值*1.1（为了美观）
        xticks = list(range(time_start, time_end + 100, 100))
        self.ax2.set_xticks(xticks)
        self.ax2.tick_params(axis='x', which='major', labelsize=7, labelrotation=90)  # 将x轴的主要刻度标签旋转45度
        self.ax2.set_xlabel('调整后时间TIME1（单位：0.1秒）', color='white')
        self.ax2.set_ylabel('速度（单位：米/秒）', color='white')
        self.ax2.set_title('所选车辆ID对时间校验效果', color='white')
        self.ax2.grid(color='lightgrey', linestyle='-', linewidth=0.2, axis='both', which='major')
        for spine in self.ax2.spines.values():
            spine.set_edgecolor('white')
        self.ax2.tick_params(colors='white')  # 设置刻度颜色为白色
        self.ax2.xaxis.label.set_color('white')  # 设置x轴标签颜色为白色
        self.ax2.yaxis.label.set_color('white')  # 设置y轴标签颜色为白色
        self.line2, = self.ax2.plot([], [], 'r-', label=f'速度序列2(ID={self.id_list2[0]})')
        self.ax2.legend()
        # 创建动画对象
        self.anim1 = FuncAnimation(
            self.fig1,
            self.update_animation1,
            init_func=lambda: [self.line1],  # 初始化函数
            frames=range(len(self.over_rate)),
            interval=50,
            blit=True
        )
        
        self.anim2 = FuncAnimation(
            self.fig2,
            self.update_animation2,
            init_func=lambda: [self.line2],
            frames=range(2000),
            interval=50,
            blit=True
        )
        self.stop_timer.start(30*1000)  # 120秒 = 120,000毫秒
    def update_animation1(self, frame):
        self.line1.set_data(range(-1000, -1000 + frame + 1), self.over_rate[:frame + 1])
        return self.line1,

    def update_animation2(self, frame):
        shifted_time = self.s2['time1'] + frame
        mask = (shifted_time >= self.ax2.get_xlim()[0]) & (shifted_time <= self.ax2.get_xlim()[1])
        self.line2.set_data(shifted_time[mask], self.s2['speed'][mask])
        return self.line2,   
    def stop_animation(self):
        """仅停止动画不重启"""
        if hasattr(self, 'anim1'):
            self.anim1.event_source.stop()  # 停止动画核心代码
            self.anim2.event_source.stop()  # 停止动画核心代码
            print("动画已自动停止")  # 添加状态提示
    def closeEvent(self, event):
        # 替换原来的timer停止逻辑
        self.anim1.event_source.stop()
        self.anim2.event_source.stop()
        super().closeEvent(event)


        

from time_validation import time_verify_1
# 示例数据输入
if __name__ == "__main__":
    # 生成示例输入数据
     # [原有数据处理代码...]
    data1 = pd.read_csv(r"data1.csv")
    data2 = pd.read_csv(r"data2.csv")
    
    # 计算方向1结果
    id_list1 = [4119]
    id_list2 = [2287]
    match_time = []
    for i in range(len(id_list1)):
        time_v, over_rate, s1, s2 = time_verify_1(data1, data2, id_list1[i], id_list2[i])
        match_time.append(time_v)
    app = QApplication(sys.argv)
    window = MyMainWindow(
        over_rate,
        s1,
        s2,
        id_list1,
        id_list2
    )
    window.show()
    sys.exit(app.exec_())