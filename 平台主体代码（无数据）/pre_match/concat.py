import numpy as np
import pandas as pd
from fastdtw import fastdtw
from utils import smooth_function,TimeChecking
import matplotlib.pyplot as plt
import logging
# ---------------------------------- 得到重叠区域 ---------------------------------- #
def concat(track1:pd.DataFrame, track2:pd.DataFrame,direction:bool)->pd.DataFrame:
    """_summary_
    Args:
        track1 (df): 左侧轨迹
        track2 (df): 右侧轨迹
        direction (bool): 车辆行驶,方向1:➡|方向0:⬅
    Returns:
        trajectory_smooth(df): 拼接好的轨迹
    """
    # 设置最终id为右侧区域的id（拼接的逻辑是区域1→区域6
    # 拼接轨迹的时间按照左侧区域的标准
    if direction==0:
        track1['track_id']=track2['track_id'].iloc[0]

    # ----------------------------- 使用DTW进行匹配，得到重叠区域 ----------------------------- #
    #left_region的x值小于right_region
    leftPoint=track2["x"].min()
    rightPoint=track1["x"].max()

    # 取出重叠区域后使用dtw匹配
    leftNearestIndex1 = (track1['x'] - leftPoint).abs().idxmin()
    leftIndex2 = track1["x"].idxmax()
    index_max= leftIndex2 if leftIndex2>=leftNearestIndex1 else leftNearestIndex1
    index_min= leftIndex2 if leftIndex2<leftNearestIndex1 else leftNearestIndex1
    leftOverlapArea= track1.loc[index_min:index_max]
    leftRemain = track1.loc[~track1.index.isin(leftOverlapArea.index)]   #筛选出track1中不属于重合段的数据存入leftremain中

    rightNearestIndex1 = (track2['x'] - rightPoint).abs().idxmin()
    rightIndex2 = track2["x"].idxmin()
    index_max= rightIndex2 if rightIndex2>=rightNearestIndex1 else rightNearestIndex1
    index_min= rightIndex2 if rightIndex2<rightNearestIndex1 else rightNearestIndex1
    rightOverlapArea = track2.loc[index_min:index_max]
    rightRemain = track2.loc[~track2.index.isin(rightOverlapArea.index)]

    trajectory_left = np.array(leftOverlapArea[['x', 'y']].values.tolist()) 
    trajectory_right = np.array(rightOverlapArea[['x', 'y']].values.tolist())

    distance, path = fastdtw(trajectory_left, trajectory_right)# ("DTW距离:", distance)("最佳匹配路径:", path)
    #填充较短的序列
    trajectory_shorter = leftOverlapArea if len(trajectory_left)<=len(trajectory_right) else rightOverlapArea
    trajectory_longer = leftOverlapArea if len(trajectory_left)>len(trajectory_right) else rightOverlapArea
    shorter_path_list = [element[0] for element in path] if len(trajectory_left)<=len(trajectory_right) else [element[1] for element in path]
    trajectory_shorter_filled=trajectory_shorter.iloc[shorter_path_list].reset_index()
    longer_path_list = [element[0] for element in path] if len(trajectory_left)>len(trajectory_right) else [element[1] for element in path]
    trajectory_longer_filled=trajectory_longer.iloc[longer_path_list].reset_index()
    
    trajectory_merged=pd.DataFrame()
    #计算均值

    for col in ['track_id', 'type', 'x', 'y', 'speed','tan_acc', 'lat_acc', 'time', 'angle', 'lane_id', 'direction']:#trajectory_longer_filled.columns:
        col_type = type(trajectory_longer_filled[col].iloc[0])
        if col_type == str:
            trajectory_merged[col]=trajectory_shorter_filled[col]
        else:
            trajectory_merged[col]=(trajectory_shorter_filled[col].astype(float)+trajectory_longer_filled[col].astype(float))/2
    # -------------------------------- 对衔接段进行拟合平滑 -------------------------------- #
    #创建flag，标志数据的来源
    #这里的逻辑修改为按照时间的先后发生
    if direction==0:
        leftRemain,rightRemain=rightRemain,leftRemain  # 针对行驶方向调换拼接顺序
        track1,track2=track2,track1
    leftRemain['flag'] = 0
    trajectory_merged['flag'] = 1
    rightRemain['flag'] = 2

    
    # -------------------------------- 这里可能产生时间错乱,需要统一不同的segments的绝对时间 -------------------------------- #
    # 判断是否会有一条轨迹覆盖另一条轨迹的情况
    if len(leftRemain)==0:
        trajectory_smooth=track2
        logging.info("A trajectory covered by another")
    elif len(rightRemain)==0:
        trajectory_smooth=track1
        logging.info("A trajectory covered by another")
    else:
        #生成合成的完整轨迹,重构时间列
        if direction == 1:
            last_time_left = leftRemain['time'].iloc[-1]
            time_increment = 0.04
            merged_df = pd.concat([trajectory_merged, rightRemain], ignore_index=True)
            new_times = np.arange(last_time_left + time_increment, last_time_left + len(merged_df) * time_increment + time_increment, time_increment)
            merged_df['time'] = new_times[:len(merged_df)]
            trajectory=pd.concat([leftRemain,merged_df], ignore_index=True)
        elif direction ==0:
            first_time_left = rightRemain['time'].iloc[0]
            time_increment = 0.04
            merged_df = pd.concat([leftRemain,trajectory_merged], ignore_index=True)
            new_times = np.arange(first_time_left - len(merged_df) * time_increment + time_increment,first_time_left + time_increment,  time_increment)
            merged_df['time'] = new_times[:len(merged_df)]
            trajectory=pd.concat([merged_df,rightRemain], ignore_index=True)

        # plt.figure()
        # plt.scatter(trajectory['x'],trajectory['y'])
        # plt.show()
        trajectory_smooth=smooth_function(trajectory,['x','y'],0.1)

    #统一ID
    trajectory_smooth["track_id"]=trajectory_smooth["track_id"].iloc[-1]
    # 统一绝对时间

    return trajectory_smooth