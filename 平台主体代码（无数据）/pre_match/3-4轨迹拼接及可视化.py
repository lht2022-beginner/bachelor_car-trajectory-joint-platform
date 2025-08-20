
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from prepro import match_retult0,match_retult1,file_3_1,file_4
from concat import concat

def calculate_distance(x1, y1, x2, y2):
    return np.sqrt((x2 - x1)**2 + (y2 - y1)**2)

def process_vehicle_data(df, start_x, start_y, sampling_interval=100, max_distance=2000, min_time_range=(900, 1800), max_allowed_distance=300):
    """
    处理车辆数据，进行采样、距离计算和过滤
    参数：
    df (pd.DataFrame): 输入的数据框，包含车辆轨迹数据
    start_x (float): 起始点的x坐标
    start_y (float): 起始点的y坐标
    sampling_interval (int): 采样间隔,默认为25
    max_distance (float): 最大累积距离的阈值,默认为2000
    min_time_range (tuple): 最小时间范围，默认为(900, 1800)
    max_allowed_distance (float): 单次采样允许的最大距离,默认为300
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
    # 筛选方向为 0/1 且累积距离大于等于0的数据
    direction_inside = int(max(df['direction']))
    sampled = sampled_df[sampled_df['direction'] == direction_inside]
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
#    filtered_sampled = filtered_sampled[~filtered_sampled['track_id'].isin(to_remove_track_ids_2)]
    # 筛掉 distance 大于最大允许距离的数据
    filtered_sampled = filtered_sampled[filtered_sampled['distance'] < max_allowed_distance]
    # 按 track_id 和 time 排序
    filtered_sampled = filtered_sampled.sort_values(by=['track_id', 'time'], ascending=[True, True])
    return filtered_sampled

#-----------------同样需要读入3-1.csv和4.csv文件
df1=pd.read_csv(file_3_1)
df2=pd.read_csv(file_4)




#---------------------------------1方向轨迹拼接可视化及结果存储-------------------------------
df_trajectory=pd.DataFrame()
df_data1=pd.DataFrame()
df_data2=pd.DataFrame()
direction=match_retult1.loc[0,'direction']
start_x = 351138.37
start_y = 3459208
for i in range(len(match_retult1)):
    a=match_retult1.loc[i,'待匹配ID']
    b=match_retult1.loc[i,'匹配结果']
    data1=df1[df1['track_id']==a]
    data2=df2[df2['track_id']==b]
    print(data1)
    print(data2)

    df_data1 = pd.concat([df_data1, data1])
    df_data2 = pd.concat([df_data2, data2])

    trajectory_smooth=concat(track1=data1,track2=data2,direction=direction)

    processed_trajectory_smooth = process_vehicle_data(trajectory_smooth, start_x, start_y)

    data2['time'] = data2['time'] + 339 / 10
    processed_data1 = process_vehicle_data(data1, start_x, start_y)
    processed_data2 = process_vehicle_data(data2, start_x, start_y)

    filtered_sampled = processed_trajectory_smooth.copy()
    # 根据 track_id 分组计算每个组的最小cumulative_distance
    min_distances = filtered_sampled.groupby('track_id')['cumulative_distance'].min()
    # 筛选初始距离小于500的 track_id（这个可能不太对，把中间路段上来的车筛掉了）
    to_remove_track_ids_1 = min_distances[min_distances > 500].index.tolist()
    # 删除满足条件的 track_id 对应的数据
    filtered_sampled_1 = filtered_sampled[~filtered_sampled['track_id'].isin(to_remove_track_ids_1)]
    # 删除满足条件的 track_id 对应的数据
    filtered_sampled = filtered_sampled.sort_values(by=['track_id', 'time'], ascending=[True, True])

    track_ids = filtered_sampled['track_id'].unique()
    color_map = plt.cm.get_cmap('viridis', len(track_ids))
    for idx, track_id in enumerate(track_ids):
        track_data = filtered_sampled[filtered_sampled['track_id'] == track_id]
        track_data = track_data.iloc[2:, ]  # 删除起始点的跳变
        plt.plot(track_data['time'], track_data['cumulative_distance'], label=f'Track ID {track_id}',
                 color=color_map(idx))
    plt.plot(processed_data1['time'], processed_data1['cumulative_distance'], color='red')
    plt.plot(processed_data2['time'], processed_data2['cumulative_distance'], color='blue')
    plt.title('1方向 时空轨迹图')
    plt.xlabel('时间')
    plt.ylabel('Cumulative Distance')
    plt.show()                    #-----------------------如果想要让方向1的所有数据显示在一张图里，请注释掉这一行代码
plt.title('1方向 时空轨迹图')
plt.xlabel('时间')
plt.ylabel('Cumulative Distance')
plt.show()
'''
#-----存储1方向拼接好的轨迹,及其相关数据-----------------------
df_trajectory.to_csv(r'D:\【同济大学】\24年交科\实验1111111111111\1方向 拼接好的轨迹.csv')  #这是1方向拼接好的所有轨迹的数据表
df_data1.to_csv(r'D:\【同济大学】\24年交科\实验1111111111111\1方向 待匹配ID的数据.csv')    #这是3-1.csv里面1方向上需要拼接进行拼接的ID的数据表，这里存入csv其实没有太大用，可以注释掉
df_data2.to_csv(r'D:\【同济大学】\24年交科\实验1111111111111\1方向 匹配对象的数据.csv')     #这是4.csv里面1方向上需要拼接进行拼接的ID的数据表，这里存入csv其实没有太大用，可以注释掉
'''




#---------------------------------0方向轨迹拼接可视化及结果存储-------------------------------

df_trajectory = pd.DataFrame()
df_data1 = pd.DataFrame()
df_data2 = pd.DataFrame()
direction = match_retult0.loc[0, 'direction']
start_x = 351138.37
start_y = 3459208
for i in range(len(match_retult1)):
    a = match_retult0.loc[i, '待匹配ID']
    b = match_retult0.loc[i, '匹配结果']
    data1 = df1[df1['track_id'] == a]
    data2 = df2[df2['track_id'] == b]
    print(data1)
    print(data2)

    df_data1 = pd.concat([df_data1, data1])
    df_data2 = pd.concat([df_data2, data2])

    trajectory_smooth = concat(track1=data1, track2=data2, direction=direction)

    processed_trajectory_smooth = process_vehicle_data(trajectory_smooth, start_x, start_y)

    data2['time'] = data2['time'] + (339+17+16-1)/10
    processed_data1 = process_vehicle_data(data1, start_x, start_y)
    processed_data2 = process_vehicle_data(data2, start_x, start_y)

    filtered_sampled = processed_trajectory_smooth.copy()
    # 根据 track_id 分组计算每个组的最小cumulative_distance
    min_distances = filtered_sampled.groupby('track_id')['cumulative_distance'].min()
    # 筛选初始距离小于500的 track_id（这个可能不太对，把中间路段上来的车筛掉了）
    to_remove_track_ids_1 = min_distances[min_distances > 500].index.tolist()
    # 删除满足条件的 track_id 对应的数据
    filtered_sampled_1 = filtered_sampled[~filtered_sampled['track_id'].isin(to_remove_track_ids_1)]
    # 删除满足条件的 track_id 对应的数据
    filtered_sampled = filtered_sampled.sort_values(by=['track_id', 'time'], ascending=[True, True])

    track_ids = filtered_sampled['track_id'].unique()
    color_map = plt.cm.get_cmap('viridis', len(track_ids))
    for idx, track_id in enumerate(track_ids):
        track_data = filtered_sampled[filtered_sampled['track_id'] == track_id]
        track_data = track_data.iloc[2:, ]  # 删除起始点的跳变
        plt.plot(track_data['time'], track_data['cumulative_distance'], label=f'Track ID {track_id}',
                 color=color_map(idx))
    plt.plot(processed_data1['time'], processed_data1['cumulative_distance'], color='red')
    plt.plot(processed_data2['time'], processed_data2['cumulative_distance'], color='blue')
    plt.title('0方向 时空轨迹图')
    plt.xlabel('时间')
    plt.ylabel('Cumulative Distance')
    plt.show()  # -----------------------如果想要让方向1的所有数据显示在一张图里，请注释掉这一行代码
plt.title('0方向时空轨迹图')
plt.xlabel('时间')
plt.ylabel('Cumulative Distance')
plt.show()

# ----存储0方向拼接好的轨迹，及其相关数据-----------------------
df_trajectory.to_csv(r'D:\【同济大学】\24年交科\实验1111111111111\0方向 拼接好的轨迹.csv')  # 这是1方向拼接好的所有轨迹的数据表
# df_data1.to_csv(r'D:\【同济大学】\24年交科\实验1111111111111\0方向 待匹配ID的数据.csv')  # 这是3-1.csv里面1方向上需要拼接进行拼接的ID的数据表，这里存入csv其实没有太大用，可以注释掉
# df_data2.to_csv(r'D:\【同济大学】\24年交科\实验1111111111111\0方向 匹配对象的数据.csv')  # 这是4.csv里面1方向上需要拼接进行拼接的ID的数据表，这里存入csv其实没有太大用，可以注释掉





