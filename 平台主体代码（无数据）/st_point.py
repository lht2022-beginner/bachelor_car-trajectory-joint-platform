import numpy as np
import pandas as pd
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import *
from PyQt5.QtCore import *
from PyQt5.QtWidgets import *
from PyQt5.QtGui import QImage, QPixmap
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas

def calculate_distance(x1, y1, x2, y2):
        return np.sqrt((x2 - x1)**2 + (y2 - y1)**2)
def process_vehicle_data(df, start_x, start_y, sampling_interval=10, max_distance=2000, min_time_range=(900, 1800), max_allowed_distance=300):
        """
        处理车辆数据，进行采样、距离计算和过滤
        （内容保持不变）
        """
        """
        处理车辆数据，进行采样、距离计算和过滤
        参数：
        df (pd.DataFrame): 输入的数据框，包含车辆轨迹数据
        start_x (float): 起始点的x坐标
        start_y (float): 起始点的y坐标
        sampling_interval (int): 采样间隔，默认为25
        max_distance (float): 最大累积距离的阈值，默认为2000
        min_time_range (tuple): 最小时间范围，默认为(900, 1800)
        max_allowed_distance (float): 单次采样允许的最大距离，默认为300
        返回值：
        pd.DataFrame: 处理后和筛选后的数据框
        """
        # 创建一个存储采样后数据的数据框
        sampled_df = pd.DataFrame()
        # 获取所有不同的 track_id
        track_ids = df['track_id'].unique()
        # 遍历每个 track_id，进行采样和距离计算
        for track_id in track_ids:
            track_data = df[df['track_id'] == track_id]
            # 采样：每隔指定单位取一个样本
            sampled_data = track_data.iloc[::sampling_interval, :].reset_index(drop=True)
            # 将第一个数据点设置为起始点
            sampled_data.loc[0, 'x'] = start_x
            sampled_data.loc[0, 'y'] = start_y
            # 计算每次采样后的行驶距离
            sampled_data['distance'] = calculate_distance(sampled_data['x'].shift(), sampled_data['y'].shift(),
                                                        sampled_data['x'], sampled_data['y'])
            # 累积距离
            sampled_data['cumulative_distance'] = sampled_data['distance'].cumsum().fillna(0)
            # 添加采样数据到总数据框
            sampled_data['track_id'] = track_id
            sampled_df = pd.concat([sampled_df, sampled_data], ignore_index=True)
        # 筛选方向为1且累积距离大于等于0的数据
        sampled = sampled_df[sampled_df['direction'] == 1]
        sampled = sampled[sampled['cumulative_distance'] >= 0]
        # 根据 track_id 分组计算每个组的最大 cumulative_distance
        max_distances = sampled.groupby('track_id')['cumulative_distance'].max()
        # 根据 track_id 分组计算每个组的最小 time
        min_times = sampled.groupby('track_id')['time'].min()
        # 根据条件筛选需要删除的 track_id
        to_remove_track_ids_1 = max_distances[(max_distances > max_distance) | (max_distances < 0)].index.tolist()
    #  to_remove_track_ids_2 = min_times[(min_times > min_time_range[1]) & (min_times < min_time_range[0])].index.tolist()
        # 删除满足条件的 track_id 对应的数据
        filtered_sampled = sampled[~sampled['track_id'].isin(to_remove_track_ids_1)]
        #filtered_sampled = filtered_sampled[~filtered_sampled['track_id'].isin(to_remove_track_ids_2)]
        # 筛掉 distance 大于最大允许距离的数据
        filtered_sampled = filtered_sampled[filtered_sampled['distance'] < max_allowed_distance]
        # 按 track_id 和 time 排序
        filtered_sampled = filtered_sampled.sort_values(by=['track_id', 'time'], ascending=[True, True])
        return filtered_sampled


class PointDrawer:
    update_frame = pyqtSignal(object)
    status_signal = pyqtSignal(str)  # 新增状态信号
    def __init__(self, file_path, draw_label):
        self.file_path = file_path
        self.draw_label = draw_label
        self.current_frame = 0
        self.sorted_unique_times = []
        self.filtered_df = None
        self.fig = None
        self.ax = None
        self.tracks = {}
        self.colors = plt.cm.tab10.colors
        self.initialize_data()
        self.setup_animation()


    def initialize_data(self):
        df = pd.read_csv(self.file_path)
        df = df[df['time'] < 300]
        start_x, start_y = 351138.37, 3459208
        processed_df = process_vehicle_data(df, start_x, start_y)
        self.filtered_df = processed_df[processed_df['time'] < 300].sort_values(by=['time', 'track_id'])
        self.sorted_unique_times = sorted(self.filtered_df['time'].unique())
    def setup_animation(self):
        # 初始化图形
        self.fig, self.ax = plt.subplots(figsize=(12, 6))
        self.ax.set_xlim(self.sorted_unique_times[0], self.sorted_unique_times[-1])
        self.ax.set_ylim(self.filtered_df['cumulative_distance'].min()*0.9, 
                        self.filtered_df['cumulative_distance'].max()*1.1)
        self.ax.set_xlabel('Time')
        self.ax.set_ylabel('Cumulative Distance')

        # 初始化轨迹线
        for idx, track_id in enumerate(self.filtered_df['track_id'].unique()):
            line, = self.ax.plot([], [], 'o-', color=self.colors[idx % len(self.colors)])
            self.tracks[track_id] = {'line': line, 'xdata': [], 'ydata': []}

        # 设置定时器
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(50)  # 控制帧率


    def update_frame(self):
        if self.current_frame >= len(self.sorted_unique_times):
            self.timer.stop()
            return

        current_time = self.sorted_unique_times[self.current_frame]
        current_data = self.filtered_df[self.filtered_df['time'] == current_time]

        # 更新每条轨迹的数据
        for track_id, track in self.tracks.items():
            track_points = current_data[current_data['track_id'] == track_id]
            if not track_points.empty:
                x = track_points['time'].values[0]
                y = track_points['cumulative_distance'].values[0]
                track['xdata'].append(x)
                track['ydata'].append(y)
                track['line'].set_data(track['xdata'], track['ydata'])

        # 渲染到QPixmap
        self.fig.canvas.draw()
        img = QImage(self.fig.canvas.buffer_rgba(), 
                    self.fig.canvas.get_width_height()[0],
                    self.fig.canvas.get_width_height()[1],
                    QImage.Format_ARGB32)
        # 🚀 **按 `label` 大小缩放图像**
        label_width = self.draw_label.width()
        label_height = self.draw_label.height()
        pixmap = QPixmap.fromImage(img).scaled(label_width, label_height, Qt.KeepAspectRatio, Qt.SmoothTransformation)

        # 🚀 **使图像居中**
        label_x = (self.draw_label.width() - pixmap.width()) // 2
        label_y = (self.draw_label.height() - pixmap.height()) // 2
        self.draw_label.setPixmap(pixmap)
        self.draw_label.setAlignment(Qt.AlignCenter)  # 确保 QLabel 也居中
        self.current_frame += 1
