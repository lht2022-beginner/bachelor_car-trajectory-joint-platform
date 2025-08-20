
import matplotlib.pyplot as plt
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False
from typing import Optional,Union
import pandas as pd
import numpy as np
import seaborn as sns


# data1=pd.read_csv(r"C:\Users\李昊曈\Desktop\wsw代码\data1.csv")
# #data1=pd.read_csv(r"D:\【同济大学】\24年交科\轨迹数据csv\3-1.csv")
# data2=pd.read_csv(r"C:\Users\李昊曈\Desktop\wsw代码\data1.csv")
# #print(data1.columns)
# pd.set_option('mode.chained_assignment', None)

from PyQt5.QtWidgets import QApplication, QLabel, QMainWindow



def xy_scatter_distribution(data1,direction=None,lane_id=None,xrange=(-10000000,10000000),yrange=(-10000000,10000000),plot_or_scatter='scatter'):
    '''

    Args:
        data1:  输入数据
        direction:  所需要绘制的车辆行驶方向
        lane_id: 所需要绘制的车道
        xrange: 所需要绘制的X坐标范围
        yrange: 所需要绘制的Y坐标范围
        plot_or_scatter: 选择是绘制折线图还是散点图，默认散点图

    Returns:

    '''
    fig, ax = plt.subplots(figsize=(8, 6), facecolor='black')    #调整比例，15×5
    ax.patch.set_facecolor('black')
    ax.grid(color='lightgrey', linestyle='-', linewidth=0.2, axis='both', which='major')
    for spine in ax.spines.values():
        spine.set_edgecolor('white')
    ax.tick_params(colors='white')
    ax.xaxis.label.set_color('white')
    ax.yaxis.label.set_color('white')
    #ax.spines['right'].set_visible(False)
    #ax.spines['top'].set_visible(False)
    ax.set_xlabel('X坐标', color='white')
    ax.set_ylabel('Y坐标', color='white')
    #xticks = list(range(int(min(data1['x']))-1, int(max(data1['x']))+1, 10))
    #ax.set_xticks(xticks)
    ax.tick_params(axis='x', which='major', labelsize=7, labelrotation=90)
    #yticks = list(range(int(min(data1['y']))-1, int(max(data1['y']))+1, 5))
    #ax.set_yticks(yticks)
    ax.tick_params(axis='y', which='major', labelsize=7, labelrotation=0)

    condition = (data1['x'] > xrange[0]) & (data1['x']< xrange[1]) & (data1['y'] > yrange[0]) & (data1['y']< yrange[1])
    data_filtered = data1[condition]
    if data_filtered.empty:
        print('非常抱歉，没有找到满足您给出的筛选条件的数据！')
        return

    if isinstance(direction, (int, float)):
        data_filtered = data_filtered[data_filtered['direction'] == direction]
    if isinstance(lane_id, (int, float)):
        data_filtered = data_filtered[data_filtered['lane_id'] == lane_id]
    if data_filtered.empty:
        print('非常抱歉，没有找到满足您给出的筛选条件的数据！')
        return

    track_list=list(data_filtered['track_id'].unique())
    if plot_or_scatter=='plot':
        for i in track_list:
            data_section=data_filtered[data_filtered['track_id']==i]
            ax.plot(np.array(data_section['x']),np.array(data_section['y']))
    else:
        for i in track_list:
            data_section = data_filtered[data_filtered['track_id'] == i]
            ax.scatter(np.array(data_section['x']), np.array(data_section['y']),s=1)
    plt.show()

def boxplot(
    data1, 
    ax,
    feature='speed',
    data_range=(-1000, 1000)  # 修改参数名避免与内置函数冲突
) -> None:
    """
    在黑色背景的ax上绘制带定制样式的箱线图

    Args:
        data1 (pd.DataFrame): 输入数据集
        ax (matplotlib.axes.Axes): 要绘图的坐标系对象
        feature (str, optional): 分析的特征变量，默认为'speed'
        data_range (tuple, optional): 数据过滤范围，默认为(-1000, 1000)

    Returns:
        None: 直接在传入的ax上绘图
    """
    # 清空坐标系
    ax.clear()

    # 主题与样式设置（集中管理颜色参数）
    DARK_THEME_STYLE = {
        'background_color': 'black',
        'text_color': 'white',
        'grid_color': 'lightgrey',
        'box_color': '#00FA9A',
        'median_color': 'yellow'
    }
    
    # 应用Seaborn主题
    sns.set_theme(style="ticks")
    plt.rcParams.update({
        'font.sans-serif': ['SimHei'], 
        'axes.unicode_minus': False,
        'axes.facecolor': DARK_THEME_STYLE['background_color'],
        'figure.facecolor': DARK_THEME_STYLE['background_color']
    })

    
    # 数据预处理
    # 提前过滤数据范围
    filtered_data = data1[(data1[feature].between(*data_range))].copy()
    
    # 预计算标签（避免在绘图时实时计算）
    filtered_data['direction_lane_label'] = (
        filtered_data['direction'].astype(int).astype(str) + "方向-" +
        filtered_data['lane_id'].astype(str) + "车道"
    )
    
    # 使用matplotlib原生箱线图（比seaborn更快）
    groups = filtered_data.groupby('direction_lane_label')[feature]
    
    # 预计算统计量
    stats = [{
        'label': label,
        'mean': group.mean(),
        'med': group.median(),
        'q1': group.quantile(0.25),
        'q3': group.quantile(0.75),
        'whislo': group.quantile(0.05),  # 自定义须线范围
        'whishi': group.quantile(0.95)
    } for label, group in groups]

    # 使用matplotlib的bxp绘图
    # 绘制箱线图（参数集中管理）
    # 在bxp参数中添加whisker样式设置
    whiskerprops = dict(
        color='white',  # 白色须线
        linewidth=1.5,  # 适当加粗
        linestyle='-'   # 实线
    )
    boxprops = dict(
        linewidth=2, 
        edgecolor=DARK_THEME_STYLE['box_color'],
        facecolor='#00FFFF', 
        alpha=0.5
    )
    
    ax.bxp(
        stats,
        showfliers=False,  # 关闭离群点显示
        patch_artist=True,
        boxprops=boxprops,
        medianprops=dict(
            color='yellow', 
            linewidth=2.5
        ),
        whiskerprops=whiskerprops
    )
    
    
    # 坐标系样式设置,Ui有了,不要再动
    ax.set_facecolor(DARK_THEME_STYLE['background_color'])
    ax.grid(
        True, 
        color=DARK_THEME_STYLE['grid_color'], 
        linestyle='-', 
        linewidth=0.2,
        alpha=0.5
    )
    
    # 边框处理
    for spine in ax.spines.values():
        spine.set_edgecolor('white')
        spine.set_linewidth=1
    ax.spines['top'].set_visible(False)

    # 标签与标题
    ax.set_title(
        f"“{feature}”参数分车辆行驶方向和车道箱型图", 
        color=DARK_THEME_STYLE['text_color'], 
        fontsize=16
    )
    ax.set_xlabel(
        '车辆行驶方向与车道', 
        color=DARK_THEME_STYLE['text_color'], 
        fontsize=10
    )
    
    # 动态生成ylabel
    unit_mapping = {
        'speed': '速度 (单位：米/秒)',
        'tan_acc': '切向加速度 (单位：米/秒²)', 
        'lat_acc': '纵向加速度 (单位：米/秒²)'
    }
    ax.set_ylabel(
        unit_mapping.get(feature, '未知变量'), 
        color=DARK_THEME_STYLE['text_color'], 
        fontsize=14
    )

    # 刻度设置
    ax.tick_params(axis='both', colors=DARK_THEME_STYLE['text_color'])
    ax.set_yticks(np.linspace(*data_range, 11))  # 使用数据范围生成刻度
    
    # 自动旋转x轴标签避免重叠
    plt.setp(
        ax.get_xticklabels(), 
        rotation=30, 
        ha='right', 
        rotation_mode='anchor',
        fontsize=8
    )


def histogram_and_cdf(
    data1: pd.DataFrame,
    ax: plt.Axes,
    feature: str = 'speed',
    data_range: tuple = (-1000, 1000),  # 重命名避免关键字冲突
    direction: Optional[Union[int, list]] = None,
    lane_id: Optional[Union[int, list]] = None,
    bin_number: int = 30
) -> None:
    """
    在黑色背景的ax上绘制带CDF的直方图
    
    Args:
        data1: 输入数据集
        ax: 要绘图的坐标系对象
        feature: 分析的特征变量，默认为'speed'
        data_range: 数据过滤范围，默认为(-1000, 1000)
        direction: 筛选的行驶方向（支持单个值或列表）
        lane_id: 筛选的车道ID（支持单个值或列表）
        bin_number: 直方图分箱数量，默认为30
    """
    # 样式配置字典
    DARK_THEME_STYLE = {
        'background': 'black',
        'text_color': 'white',
        'hist_color': '#00FA9A',
        'cdf_color': 'red',
        'grid_color': 'lightgrey'
    }

    # 数据预处理
    filtered_data = data1[
        (data1[feature] > data_range[0]) & 
        (data1[feature] < data_range[1])
    ].copy()

    # 方向筛选（支持多选）
    if direction is not None:
        if not isinstance(direction, list):
            direction = [direction]
        filtered_data = filtered_data[filtered_data['direction'].isin(direction)]
    
    # 车道筛选（支持多选）
    if lane_id is not None:
        if not isinstance(lane_id, list):
            lane_id = [lane_id]
        filtered_data = filtered_data[filtered_data['lane_id'].isin(lane_id)]

    # 空数据检查
    if filtered_data.empty:
        ax.text(0.5, 0.5, '未找到匹配数据', 
               ha='center', va='center', 
               color='white', fontsize=14)
        return

    # 清空坐标系并设置背景
    ax.clear()
    # 坐标系样式设置,Ui有了,不要再动
    ax.set_facecolor(DARK_THEME_STYLE['background'])
    # 绘制直方图
    n, bins, _ = ax.hist(
        filtered_data[feature],
        bins=bin_number,
        color=DARK_THEME_STYLE['hist_color'],
        alpha=0.7,
        edgecolor='black',
        linewidth=1
    )
    
    # 计算CDF
    cdf = n.cumsum() / n.sum()
    cdf_x = bins[:-1] + np.diff(bins)/2  # 使用bin中心点

    # 创建双坐标轴
    ax2 = ax.twinx()
    
    # 绘制CDF曲线
    ax2.plot(
        cdf_x, cdf,
        color=DARK_THEME_STYLE['cdf_color'],
        linewidth=2.5,
        alpha=0.8,
        marker='o',
        markersize=4
    )

    # 坐标轴样式设置
    ax.tick_params(axis='y', labelcolor=DARK_THEME_STYLE['hist_color'])
    ax.tick_params(axis='x', labelcolor=DARK_THEME_STYLE['text_color'])
    ax2.tick_params(axis='y', labelcolor=DARK_THEME_STYLE['cdf_color'])
    
    # 网格线设置
    ax.grid(
        True, 
        color=DARK_THEME_STYLE['grid_color'], 
        linestyle='--', 
        linewidth=0.5,
        alpha=0.3
    )
    ax.set_axisbelow(True)  # 确保网格在数据下方

    # 标签设置
    unit_mapping = {
        'speed': '米/秒',
        'tan_acc': '米/秒²',
        'lat_acc': '米/秒²'
    }
    ax.set_xlabel(
        f'车辆{feature}（单位：{unit_mapping.get(feature, "未知单位")}）',
        color=DARK_THEME_STYLE['text_color'],
        fontsize=12
    )
    ax.set_ylabel('频次', color=DARK_THEME_STYLE['hist_color'], fontsize=12)
    ax2.set_ylabel('累计频率', color=DARK_THEME_STYLE['cdf_color'], fontsize=12)

    # 标题动态生成
    direction_label = "所有" if direction is None else "、".join(map(str, direction))
    lane_label = "所有" if lane_id is None else "、".join(map(str, lane_id))
    ax.set_title(
        f"{direction_label}方向-{lane_label}车道 {feature}分布",
        color=DARK_THEME_STYLE['text_color'],
        fontsize=14,
        pad=20
    )

    # 调整布局
    ax2.spines['right'].set_color(DARK_THEME_STYLE['cdf_color'])
    ax2.spines['left'].set_color(DARK_THEME_STYLE['hist_color'])
    for spine in ax.spines.values():
        spine.set_color(DARK_THEME_STYLE['text_color'])

from typing import Optional, Union, List
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from scipy.ndimage import gaussian_filter1d
from matplotlib.collections import LineCollection
def feature_time_varying_graph(
    data: pd.DataFrame,
    ax: plt.Axes,
    feature: str = 'speed',
    data_range: tuple = (-1000, 1000),
    time_range: tuple = (0, 10_000_000),
    direction: Optional[Union[int, List[int]]] = None,
    lane_id: Optional[Union[int, List[int]]] = None,
    track_ids: List[int] = None
) -> None:
    """
    在黑色背景坐标系上绘制时变特征曲线
    
    Args:
        data: 输入数据集
        ax: 要绘图的坐标系对象
        feature: 分析的特征变量，默认为'speed'
        data_range: 特征值过滤范围，默认(-1000, 1000)
        time_range: 时间筛选范围，默认(0, 10,000,000)
        direction: 筛选的行驶方向（支持单个值或列表）
        lane_id: 筛选的车道ID（支持单个值或列表）
        track_ids: 指定要绘制的车辆ID列表，默认None表示全部
    """
    # 样式配置
    DARK_THEME = {
        'background': 'black',
        'text_color': 'white',
        'line_color': 'yellow',
        'grid_color': 'lightgrey',
        'alpha': 0.3
    }

    # 数据预处理
    filtered_data = data[
        (data['time'].between(*time_range)) &
        (data[feature].between(*data_range))
    ].copy()

    # 空数据检查
    if filtered_data.empty:
        ax.text(0.5, 0.5, '未找到匹配数据', 
               ha='center', va='center', 
               color=DARK_THEME['text_color'], fontsize=14)
        return

    # 方向筛选（支持多选）
    if direction is not None:
        if not isinstance(direction, list):
            direction = [direction]
        filtered_data = filtered_data[filtered_data['direction'].isin(direction)]
    
    # 车道筛选（支持多选）
    if lane_id is not None:
        if not isinstance(lane_id, list):
            lane_id = [lane_id]
        filtered_data = filtered_data[filtered_data['lane_id'].isin(lane_id)]

    # 车辆ID筛选
    if track_ids:
        filtered_data = filtered_data[filtered_data['track_id'].isin(track_ids)]
    
    # 最终数据检查
    if filtered_data.empty:
        ax.text(0.5, 0.5, '筛选后无数据', 
               ha='center', va='center', 
               color=DARK_THEME['text_color'], fontsize=12)
        return

    # 清空坐标系并设置样式
    ax.clear()
    # 坐标系样式设置,Ui有了,不要再动
    ax.set_facecolor(DARK_THEME['background'])
    # 设置坐标轴样式
    ax.tick_params(axis='x', colors=DARK_THEME['text_color'], labelsize=8, rotation=45)
    ax.tick_params(axis='y', colors=DARK_THEME['text_color'], labelsize=8)
    ax.set_xlabel('时间（秒）', color=DARK_THEME['text_color'], fontsize=10)
    ax.set_ylabel(feature, color=DARK_THEME['text_color'], fontsize=10)
    
    # 网格线设置
    ax.grid(
        True, 
        color=DARK_THEME['grid_color'], 
        linestyle='--', 
        linewidth=0.5,
        alpha=0.3
    )

    # 绘制时变曲线
    for track_id, group in filtered_data.groupby('track_id'):
        ax.plot(
            group['time'], 
            group[feature],
            color=DARK_THEME['line_color'],
            linewidth=1.2,
            alpha=DARK_THEME['alpha'],
            label=f'ID={track_id}'
        )

    # 动态生成标题
    direction_label = "所有" if direction is None else "、".join(map(str, direction))
    lane_label = "所有" if lane_id is None else "、".join(map(str, lane_id))
    time_label = f"{time_range[0]}—{time_range[1]}秒"
    ax.set_title(
        f"{direction_label}方向-{lane_label}车道 {feature}时变曲线\n({time_label})",
        color=DARK_THEME['text_color'],
        fontsize=12,
        pad=15
    )
# def feature_time_varying_graph(
#     data: pd.DataFrame,
#     ax: plt.Axes,
#     feature: str = 'speed',
#     data_range: tuple = (-1000, 1000),
#     time_range: tuple = (0, 10_000_000),
#     direction: Optional[Union[int, List[int]]] = None,
#     lane_id: Optional[Union[int, List[int]]] = None,
#     track_ids: List[int] = None,
#     filter_type: str = None,
#     filter_kwargs: dict = None,
#     trim_outliers: float = None  # 新增异常值截断参数
# ) -> None:
#     """
#     在黑色背景坐标系上绘制时变特征曲线（优化版）
    
#     Args:
#         filter_type: 滤波类型（'moving_average'/'gaussian'）
#         filter_kwargs: 滤波参数（窗口大小/标准差等）
#         ...其他参数同原始版本...
#     """
#     # 样式配置
#     DARK_THEME = {
#         'background': 'black',
#         'text_color': 'white',
#         'line_color': 'yellow',
#         'grid_color': 'lightgrey',
#         'alpha': 0.3
#     }
#     print(f"初始数据量: {len(data)}")
#     # 新增异常值截断处理
   

#      # 修复1：处理data_range为None的情况
#     if data_range is None:
#         data_range = (data[feature].min(), data[feature].max())
#     # 修复1：合并mask定义（删除重复的mask定义）
#     mask = (
#         data['time'].between(*time_range) &
#         data[feature].between(*data_range)
#     )
    
#     # 方向筛选（支持标量和列表）
#     if direction is not None:
#         if isinstance(direction, (list, np.ndarray)):
#             mask &= data['direction'].isin(direction)
#             print(f"方向筛选后: {mask.sum()}条数据")
#         else:
#             mask &= data['direction'] == direction
    
#     # 车道筛选（支持标量和列表）
#     if lane_id is not None:
#         if isinstance(lane_id, (list, np.ndarray)):
#             mask &= data['lane_id'].isin(lane_id)
#         else:
#             mask &= data['lane_id'] == lane_id
    
#     # 车辆ID筛选
#     if track_ids is not None:
#         mask &= data['track_id'].isin(track_ids)
    
#     filtered_data = data[mask]
#     if trim_outliers and trim_outliers > 0:
#         if 0 < trim_outliers < 0.5:
#             # 计算分位数范围
#             lower = filtered_data[feature].quantile(trim_outliers/2)
#             upper = filtered_data[feature].quantile(1 - trim_outliers/2)
#             print(f"异常值截断范围: [{lower:.2f}, {upper:.2f}]")
            
#             # 应用分位数过滤
#             outlier_mask = filtered_data[feature].between(lower, upper)
#             print(f"异常值过滤移除{len(filtered_data)-outlier_mask.sum()}条数据")
#             filtered_data = filtered_data[outlier_mask]
#         else:
#             print(f"警告: trim_outliers参数应在0-0.5之间，当前值{trim_outliers}被忽略")

#     # 空数据检查
#     if filtered_data.empty:
#         ax.text(0.5, 0.5, '筛选后无数据', 
#                ha='center', va='center', 
#                color=DARK_THEME['text_color'], fontsize=14)
#         return

#     # 优化2：预排序数据
#     filtered_data = filtered_data.sort_values(by=['track_id', 'time'])
#     print(f"最终数据量: {len(filtered_data)}")

#     # 清空坐标系并设置样式
#     ax.clear()
#     ax.set_facecolor(DARK_THEME['background'])
#     ax.tick_params(axis='x', colors=DARK_THEME['text_color'], labelsize=8, rotation=45)
#     ax.tick_params(axis='y', colors=DARK_THEME['text_color'], labelsize=8)
#     ax.set_xlabel('时间（秒）', color=DARK_THEME['text_color'], fontsize=10)
#     ax.set_ylabel(feature, color=DARK_THEME['text_color'], fontsize=10)
#     ax.grid(True, color=DARK_THEME['grid_color'], linestyle='--', linewidth=0.5, alpha=0.3)

#     # 优化3：使用LineCollection批量绘制
#     line_segments = []
#     min_time, max_time = np.inf, -np.inf
#     min_val, max_val = np.inf, -np.inf
#     for track_id, group in filtered_data.groupby('track_id'):
#         # 滤波处理
#         if filter_type:
#             y = _apply_filter(group[feature].values, filter_type, filter_kwargs)
#         else:
#             y = group[feature].values
#         times = group['time'].values
#         values = y  # 滤波后的值
        
#         # 记录极值
#         min_time = min(min_time, times.min())
#         max_time = max(max_time, times.max())
#         min_val = min(min_val, values.min())
#         max_val = max(max_val, values.max())
        
#         line_segments.append(np.column_stack([times, values]))    
        
#     # 在绘制前可添加数据验证（调试用）
#     print(f"有效数据量: {len(filtered_data)}, 时间范围: [{min_time:.2f}, {max_time:.2f}], 特征值范围: [{min_val:.2f}, {max_val:.2f}]")
#     # 批量绘制线条
#     lc = LineCollection(
#         line_segments,
#         colors=DARK_THEME['line_color'],
#         linewidths=1.2,
#         alpha=DARK_THEME['alpha']
#     )
#     # 在添加LineCollection之后添加坐标轴范围自动调整
#     ax.add_collection(lc)
#     # 修复3：精确设置坐标范围
#     ax.set_xlim(min_time - 0.1*(max_time-min_time), 
#                max_time + 0.1*(max_time-min_time))
#     ax.set_ylim(min_val - 0.1*(max_val-min_val), 
#                max_val + 0.1*(max_val-min_val))

#     # 动态生成标题（原有代码保持不变）
#     # 修改后的标题生成逻辑
#     direction_label = "所有" 
#     if direction is not None:
#         if isinstance(direction, (int, float)):
#             dir_values = [direction]  # 标量转换为列表
#         else:
#             dir_values = direction    # 保持列表类型
#         direction_label = "、".join(map(str, dir_values))

#     lane_label = "所有"
#     if lane_id is not None:
#         if isinstance(lane_id, (int, float)):
#             lane_values = [lane_id]  # 标量转换为列表
#         else:
#             lane_values = lane_id
#         lane_label = "、".join(map(str, lane_values))
#     time_label = f"{time_range  [0]}—{time_range  [1]}秒"
#     ax.set_title(
#         f"{direction_label}方向-{lane_label}车道 {feature}时变曲线\n({time_label})",
#         color=DARK_THEME['text_color'],
#         fontsize=12,
#         pad=15
#     )

# def _apply_filter(
#     data: np.ndarray,
#     filter_type: str,
#     kwargs: dict = None  # 添加默认值
# ) -> np.ndarray:
#     """应用指定的滤波算法"""
#     kwargs = kwargs or {}  # 处理None值
    
#     if filter_type == 'moving_average':
#         window = kwargs.get('window_size', 5)
#         return np.convolve(data, np.ones(window)/window, mode='same')
    
#     elif filter_type == 'gaussian':
#         sigma = kwargs.get('sigma', 1)
#         return gaussian_filter1d(data, sigma=sigma)
    
#     elif filter_type == 'median':
#         window = kwargs.get('window_size', 5)
#         return np.array([np.median(data[max(0,i-window):i+1]) for i in range(len(data))])
    
#     return data
    

# data1=pd.read_csv(r"data1.csv")
# fig=plt.figure()
# ax = fig.add_subplot(111)  # 在 figure 上创建坐标系
# feature_time_varying_graph(
#     data=data1, 
#     feature='speed', 
#     ax=ax,
#     data_range=(0,50), 
#     time_range=(0,1000), 
#     direction=1, 
#     lane_id=1, 
#     filter_type='gaussian',
#     filter_kwargs={'sigma': 2},
#     trim_outliers=0.2)
# plt.show()
# #---------------------------绘制频率分布直方图和累计频率曲线-----------------------------------

# histogram_and_cdf(data1,feature='speed',range=(0,100),direction=1,lane_id=2,bin_number=30)

# #---------------------------绘制箱型图-----------------------------------

#boxplot(data1,ax=ax,feature='speed',data_range=(0,100))
# boxplot(data1,feature='tan_acc',range=(-10,10))
# boxplot(data1,feature='lat_acc',range=(-10,10))

# #---------------------------绘制时变图-----------------------------------


       
# # histogram_and_cdf(data1, feature='speed', ax=ax,  # 关键：传入 ax
# #                 data_range=(0,100), direction=1, lane_id=2, bin_number=30
# #             )

# # boxplot(data1, feature='speed', ax=ax, data_range=(0,100))
