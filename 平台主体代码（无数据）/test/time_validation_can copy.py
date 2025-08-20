import numpy as np
from PyQt5.QtWidgets import (QApplication, QMainWindow, QLabel, 
                            QWidget, QVBoxLayout)

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import sys
from PyQt5.QtWidgets import QMainWindow,QApplication,QDialog, QSizePolicy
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
class Myid(QDialog, Ui_idcanshu):
    confirmed = pyqtSignal()  

    def __init__(self):
        super(Myid, self).__init__()
        self.setupUi(self)
        self.pushButton_4.clicked.connect(self._on_confirm)
        self.pushButton_6.clicked.connect(self._on_cancel)

    def _on_confirm(self):
        self.confirmed.emit()  
        self.accept()  # 关闭对话框，返回 QDialog.Accepted

    def _on_cancel(self):
        self.reject()  # 关闭对话框，返回 QDialog.Rejected
class Evaluate(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui=Ui_tv()
        
        self.fig1 = Figure(figsize=(9, 3), facecolor='black')  # 提前创建Figure对象
        self.fig2 = Figure(figsize=(9, 3), facecolor='black')
        self.data_pool = {
            "over_rate": [],
            "s1": None,
            "s2": None,
            "id_list1": [],
            "id_list2": []
        }

        # 修改1/3：创建定时器（120秒）
        # 新增动画队列
        self.setup_ui()     # 调用修改后的setup_ui
        self.ui.pushButton_4.clicked.connect(self.show_id_dialog)  # 绑定按钮点击事件
        self.animation_queue = []
        # 修改定时器为循环模式
        self.animation_timer = QTimer()
        self.animation_timer.timeout.connect(self.check_animation_status)
        self.show()
        
    def show_id_dialog(self):
        """显示参数输入对话框"""
        dialog = Myid()
        dialog.confirmed.connect(self.start_initial_animation)  # 连接确认信号
        dialog.exec_()  # 模态显示对话框
    def start_initial_animation(self):
        """修改后的方法（移除空值检查）"""
        # 直接从data_pool获取最新数据
        # current_data = {
        #     "over_rate": self.data_pool["over_rate"],
        #     "s1": self.data_pool["s1"],
        #     "s2": self.data_pool["s2"],
        #     "id_list1": self.data_pool["id_list1"],
        #     "id_list2": self.data_pool["id_list2"]
        # }
        
        # # 将当前数据加入队列头部（根据需求选择是否插队）
        # self.animation_queue.append( current_data)
        # print(f"[调试] 插入初始数据后队列长度：{len(self.animation_queue)}")
        self.load_animation()
       
       
    def setup_ui(self):
        # 加载Qt Designer生成的界面
        self.ui.setupUi(self)  # 关键修改：将UI设置到当前窗口

        # 为widget和widget_2创建布局
        # 配置widget和widget_2的布局
        for widget in [self.ui.widget, self.ui.widget_2]:
            widget.setLayout(QVBoxLayout())
            widget.layout().setContentsMargins(0, 0, 0, 0)
            widget.layout().setSpacing(0)


        # 创建画布并关联Figure对象
        self.canvas1 = FigureCanvas(self.fig1)
        self.canvas2 = FigureCanvas(self.fig2)

        for canvas in [self.canvas1, self.canvas2]:
            canvas.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            canvas.setStyleSheet("background-color: transparent;")


        # 将画布添加到对应的widget布局中
        self.ui.widget.layout().addWidget(self.canvas1)
        self.ui.widget_2.layout().addWidget(self.canvas2)    
    

    def load_animation(self):
        # 保持原有动画配置不变，仅修改数据来源...
        if not self.animation_queue:
            print("队列中已无动画")
            return
    
        # 只弹出一次数据
        new_data = self.animation_queue.pop(0)  # 移动到try外部
        self.data_pool.update(new_data)

        try:
            self.stop_current_animation()
            #每次创建新动画前重置定时器
            self.animation_timer.stop()
            self.animation_timer.start(30*1000)  # 30秒强制中断
            s1 = self.data_pool["s1"]
            s2 = self.data_pool["s2"]
            id_list1 = self.data_pool["id_list1"]
            id_list2 = self.data_pool["id_list2"]
            over_rate=self.data_pool["over_rate"]
            if hasattr(self, 'ax1'):
                # 仅清除动态线条
                if hasattr(self, 'line1'):
                    self.line1.remove()
            else:
                self.ax1 = self.fig1.add_subplot(111)
                # ...初始化静态样式设置...
                self.ax1.patch.set_facecolor('black')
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
            # 复用现有的Axes对象
            self.ax1 = self.fig1.gca()
            self.line1, = self.ax1.plot([], [], color='red',linestyle='-',zorder=3,animated=True)
            # ...其他样式设置保持不变...
            # 同样的处理第二个图表
            if hasattr(self, 'ax2'):
                if hasattr(self, 'line2'):
                    self.line2.remove()
                    del self.line2
                    # 重新应用样式设置
                    self.setup_ax2_style(s1, s2, id_list1, id_list2)
                    # 重新创建动态线
                    self.line2, = self.ax2.plot([], [], 'r-', 
                                                label=f'速度序列2(ID={id_list2  [0]})',
                                                animated=True)
                    self.ax2.legend()
            else:
                self.ax2 = self.fig2.add_subplot(111)
                self.setup_ax2_style(s1, s2, id_list1, id_list2)
                self.line2, = self.ax2.plot([], [], 'r-', 
                                        label=f'速度序列2(ID={id_list2[0]})',
                                        animated=True)
                # 更新图例
                self.ax2.legend()
            
            # 创建动画对象（增加repeat=False）
            self.current_animation_1 = FuncAnimation(
                self.fig1,
                self.update_animation1,
                init_func=self.init_animation1,  # 独立的初始化函数
                frames=range(len(over_rate)),
                interval=50,
                blit=True,
                repeat=False
            )
            # 添加动画完成检测
            self.current_frame_1 = 0
            self.total_frames_1 = len(over_rate)
            self.current_animation_2 = FuncAnimation(
                self.fig2,
                self.update_animation2,
                init_func=self.init_animation2,
                frames=range(2000),
                interval=50,
                blit=True,
                repeat=False
            )
            self.current_frame_2 = 0
            self.total_frames_2 = 2000
            self.animation_timer.start(30*1000)
        except Exception as e:
            print(f"加载动画出错: {str(e)}")
            self.stop_current_animation()
    def setup_ax2_style(self, s1, s2, id_list1, id_list2):
        # 重新绘制静态线
        self.ax2.patch.set_facecolor('black')
         # 清除所有非动态线（静态线）
        for line in self.ax2.lines[:]:
            if not line.get_animated():
                line.remove()
        # 重新绘制静态线
        self.ax2.plot(s1['time1'], s1['speed'], 'b-', label=f'速度序列1(ID={id_list1  [0]})')
        s2_time = s2['time1'].copy() - 1000  # 可能需要根据新数据调整
        # 重新配置ax2的样式，如xlim, ylim, 标题等
        time_start = s2_time.min()
        time_end = max(s1['time1'].max(), s2_time.max() + 2000)
        speed_end = max(s1['speed'].max(), s2['speed'].max()) * 1.1
        self.ax2.set_xlim(time_start, time_end)
        self.ax2.set_ylim(0, speed_end)
        # 重新设置其他样式，如刻度、标签、颜色等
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
        self.ax2.legend()
    def init_animation1(self,):
        """专用的初始化函数"""
        self.line1.set_data([], [])
        return self.line1,

    def init_animation2(self):
        self.line2.set_data([], [])
        return self.line2,    
    def update_animation1(self, frame):
        self.current_frame_1 = frame
        over_rate = self.data_pool["over_rate"]
        self.line1.set_data(range(-1000, -1000 + frame + 1), over_rate[:frame + 1])
        return self.line1,
    def update_animation2(self, frame):
        s2 = self.data_pool["s2"]  # 使用最新数据
        self.current_frame_2 = frame
        s2_time = s2['time1'].copy() - 1000 + frame  # 使用副本并添加当前帧偏移
        valid_mask = (s2_time >= self.ax2.get_xlim()  [0]) & (s2_time <= self.ax2.get_xlim()  [1])
        self.line2.set_data(s2_time[valid_mask],s2['speed'][valid_mask])
        return self.line2,
    def check_animation_status(self):
        """更安全的动画状态检测"""
        try:
            # 检查动画对象是否存在
            anim1_active = self.current_animation_1 and self.current_animation_1.event_source
            anim2_active = self.current_animation_2 and self.current_animation_2.event_source
            
            # 获取当前帧数
            frame1 = getattr(self, 'current_frame_1', 0)
            frame2 = getattr(self, 'current_frame_2', 0)
            
            # 判断完成条件
            if (frame1 >= self.total_frames_1 - 1 or not anim1_active) or \
            (frame2 >= self.total_frames_2 - 1 or not anim2_active):
                print("检测到动画完成条件")
                self.handle_animation_complete()
                
        except Exception as e:
            print(f"状态检测出错: {str(e)}")
    def handle_animation_complete(self):
        print(f"[完成回调] 当前队列长度：{len(self.animation_queue)}")
        if self.animation_queue:
            print("[完成回调] 正在加载下一个动画...")
            self.load_animation()
        else:
            print("所有动画播放完毕，等待新数据...")
    def queue_animation(self, new_data):
        """统一数据入口"""
        # 数据完整性检查
        required_keys = ["over_rate", "s1", "s2", "id_list1", "id_list2"]
        if not all(k in new_data for k in required_keys):
            raise ValueError("动画数据缺少必要字段") 
         # 关键修改：同步更新data_pool
        self.data_pool.update({
            "over_rate": new_data["over_rate"],
            "s1": new_data["s1"],
            "s2": new_data["s2"],
            "id_list1": new_data["id_list1"],
            "id_list2": new_data["id_list2"]
        })
        
        self.animation_queue.append(new_data)
        print(f"已排队动画（当前队列长度：{len(self.animation_queue)}）")


    def update_data(self, new_data):
        """更新数据并立即播放"""
        self.data_pool.update(new_data)
        if not self.animation_timer.isActive():
            self.load_animation()
    # 修改停止方法
    def stop_current_animation(self):
       # 安全停止第一个动画
        if hasattr(self, 'current_animation_1') and self.current_animation_1 is not None:
            try:
                self.current_animation_1.event_source.stop()
            except AttributeError:
                pass  # 动画可能已经自然结束
            finally:
                self.current_animation_1 = None
        
        # 安全停止第二个动画
        if hasattr(self, 'current_animation_2') and self.current_animation_2 is not None:
            try:
                self.current_animation_2.event_source.stop()
            except AttributeError:
                pass  # 动画可能已经自然结束
            finally:
                self.current_animation_2 = None
    
    # 停止检测定时器
        self.animation_timer.stop()
        print("动画已安全停止")
    # 修改切换方法
    def show_next_animation(self):
        """立即切换动画"""
        self.handle_animation_complete()
       
    def closeEvent(self, event):
        # 替换原来的timer停止逻辑
        self.stop_current_animation()
        super().closeEvent(event)

import math
def time_verify_1(data1,data2,o,j): #相同车辆不同轨迹ID time1
    line_1=data1[(data1.track_id==o)]
    line_2=data2[(data2.track_id==j)]
    s1=line_1[['time1','speed']].iloc[:-3,:]
    s2=line_2[['time1','speed']].iloc[3:,:]
    over_rate=[]
    for i in range(-1000,1000):   #i相当于增加的矫正时间
        s3=s2.copy()
        s3['time1']=s3['time1']+i
        overlap=pd.merge(s1,s3,on=['time1'])
        #print(overlap)
        overlap['over']=abs(overlap['speed_x']-overlap['speed_y'])
        over_r=overlap['over'].mean()
        if math.isnan(over_r) == True:
            over_r=50     #相当于速度的差值，和前面的i在（-100，100)范围内的100不一样
        over_rate.append(over_r)
    time_v=over_rate.index(min(over_rate))-1000    #这里是over_rate列表中最小值对应的索引号减去100。为什么要减去100：前面range(-100,100）索引是从-100开始的，而列表索引只能从0开始，因此要减去100保持一致。
    return time_v,over_rate,s1,s2

def time_verify_0(data1,data2,o,j): #相同车辆不同轨迹ID time1
    line_1=data1[(data1.track_id==o)]
    line_2=data2[(data2.track_id==j)]
    s1=line_1[['time1','speed']].iloc[:-3,:]
    s2=line_2[['time1','speed']].iloc[3:,:]
    #s2['speed'] = s2['speed'] + 16
    over_rate=[]
    for i in range(-1000,1000):   #i相当于增加的矫正时间
        s3=s2.copy()
        s3['time1']=s3['time1']+i
        overlap=pd.merge(s1,s3,on=['time1'])
        #print(overlap)
        overlap['over']=abs(overlap['speed_x']-overlap['speed_y'])
        over_r=overlap['over'].mean()
        if math.isnan(over_r) == True:
            over_r=50     #相当于速度的差值，和前面的i在（-100，100)范围内的100不一样
        over_rate.append(over_r)
    time_v=over_rate.index(min(over_rate))-1000    #这里是over_rate列表中最小值对应的索引号减去100。为什么要减去100：前面range(-100,100）索引是从-100开始的，而列表索引只能从0开始，因此要减去100保持一致。
    return time_v,over_rate,s1,s2

# 示例数据输入
if __name__ == "__main__":
    # 生成示例输入数据
    app = QApplication(sys.argv)
    window = Evaluate( )
     # [原有数据处理代码...]
    data1 = pd.read_csv(r"data1.csv")
    data2 = pd.read_csv(r"data2.csv")
    
    # 计算方向1结果
    id_list1 = [4119]
    id_list2 = [2287]
    match_time = []
    for i in range(len(id_list1)):
        time_v_1, over_rate, s1, s2 = time_verify_1(data1, data2, id_list1[i], id_list2[i])
        match_time.append(time_v_1)
        #over_rate=over_rate=573
    initial_data = {
        "over_rate": over_rate,
        "s1": s1,
        "s2": s2,
        "id_list1": id_list1,
        "id_list2": id_list2
    }
    window.queue_animation(initial_data)
    new_id_list1=[120]
    new_id_list2=[27]
    match_time=[]
    for i in range(len(new_id_list1)):
        time_v_0, new_over_rate, new_s1_data, new_s2_data = time_verify_0(data1, data2, new_id_list1[i], new_id_list2[i])
        match_time.append(time_v_0)
        #over_rate=573
    # 加入第二个动画数据
    new_data = {
        "over_rate": new_over_rate,
        "s1": new_s1_data,
        "s2": new_s2_data,
        "id_list1": new_id_list1,
        "id_list2": new_id_list2
    }
    # 当生成新数据时（可以循环调用）
    # 首次播放
    window.queue_animation(new_data)
    window.show()
    sys.exit(app.exec_())
