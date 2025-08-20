
# %%
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import warnings
from dwt import dtw_distance1 ,ini_point
import sys
import time
import dtw_iden
import list_iden
from dtw_iden import dtw_main ,dataclean ,queshi1 ,queshi2 ,time_verify
from list_iden import pick_match ,se_match ,split ,sequence ,GeneralEquation
from prepro import data1,data2,dt3,dt4
# ============1方向==========
def match_1(k1, k2):  # 1方向匹配
    starttime = time.time()
    result = pd.DataFrame()
    list_result = pd.DataFrame()
    dtw_result = pd.DataFrame()
    for j in range(1, 3):
        df4_11 = pick_match(j, 1, dt4)
        df3_11 = pick_match(j, 1, dt3)
        df4_11.loc[:, 'time1'] = df4_11.loc[:, 'time1'].values + time_v
        data_copy = data2.loc[(data2['direction'] == 1), :]
        for k in range(k1, k2):
            df3_111 = df3_11.loc[(df3_11.time1 > 120 * k-5) & (df3_11.time1 <= 120 * (k + 1)+5), :]
            df4_111 = df4_11.loc[(df4_11.time1 > 120 * k-5) & (df4_11.time1 <= 120 * (k + 1)+5), :]

            # 到达序列编码与对齐
            mt = np.array([df3_111['track_id'].values, df4_111['track_id'].values])
            #print('mt\n',mt)    #输出到达序列，方便纠错

            #--------------------------------------到达序列匹配方法---------------------------------
            mat1 = se_match(mt)
            mat1 = mat1.drop_duplicates()
            if len(mat1)==1:
                print('----ATTENTION：1方向、{:d}车道、k={:d}min时，没有需要匹配的车辆ID------------------------：'.format(j,k))
                continue
            mat2 = mat1.iloc[1:, :]
            mat2 = mat2.reset_index(drop=True).astype(int)   #因代码需要，mat1的第一行恒为0。所以为了不影响匹配率的计算，这里把第一行去除，赋值为mat2
            mat2.columns=[['待匹配ID','匹配结果']]
            print('------------------------1方向、{:d}车道、k={:d}min时------------------------：'.format(j,k))
            print('(1) 到达序列匹配结果为：\n{}'.format(mat2))       
            mat3=mat2.copy()
            mat3['time1'] = k
            mat3['lane_id'] = j
            list_result= pd.concat([list_result, mat3], ignore_index=True)

            # --------------------------------------DTW匹配方法---------------------------------
            pick_id=mat1.p1_ID[-10:].values
            data_t=pd.DataFrame()
            for i in pick_id:
                r=data1.loc[data1.track_id == i,:]
                data_t = pd.concat([data_t, r], ignore_index=True)
            re1=dtw_main(data_t,data_copy,time_v)
            re2=re1[['p1_ID','p2_ID_m1','p2_ID_m2']]
            re2.columns=[['待匹配ID','匹配对象1','匹配对象2']]
            print('(2) DTW匹配结果为:\n{}'.format(re2))
            re2.drop(columns=['匹配对象2'],inplace=True)
            re2['time1'] = k
            re2['lane_id'] = j
            dtw_result = pd.concat([dtw_result, re2], ignore_index=True)

            # --------------------------------------整合两种方法的输出结果---------------------------------
            for i in range(len(mat2)):
                if mat2.loc[i,'匹配结果'][0]==0:
                        mat2.iloc[i, 1] = re2.loc[i, '匹配对象1'][0]
            print('(3) 整合后的最终匹配结果为：\n{}'.format(mat2))
            mat2['time1'] = k
            mat2['lane_id'] = j
            result = pd.concat([result, mat2], ignore_index=True)
        result['direction'] = 1
        list_result['direction'] = 1
        dtw_result['direction'] = 1
    endtime = time.time()
    print('总共的时间为:', round(endtime - starttime, 2), 'secs')
    return result,list_result,dtw_result

# 0方向匹配
def match_0(k1, k2):
    starttime = time.time()
    result = pd.DataFrame()
    list_result = pd.DataFrame()
    dtw_result = pd.DataFrame()
    for j in range(1, 3):
        df4_11 = pick_match(j, 0, dt4)
        df3_11 = pick_match(j, 0, dt3)
        df4_11.loc[:, 'time1'] = df4_11.loc[:, 'time1'].values + time_v
        data_copy = data2.loc[(data2['direction'] == 0), :]
        for k in range(k1, k2):
            # 筛选待匹配的数据
            
            df3_111 = df3_11.loc[(df3_11.time1 > 120 * k-5) & (df3_11.time1 <= 120 * (k + 1)+5), :]
            df4_111 = df4_11.loc[(df4_11.time1 > 120 * k-5) & (df4_11.time1 <= 120 * (k + 1)+5), :]
            # 到达序列编码与对齐
            mt = np.array([df3_111['track_id'].values, df4_111['track_id'].values])
            #print('mt\n',mt)    #输出到达序列，方便纠错

            #--------------------------------------到达序列匹配方法---------------------------------
            mat1 = se_match(mt)
            mat1 = mat1.drop_duplicates()
            if len(mat1)==1:
                print('----ATTENTION:0方向、{:d}车道、k={:d}min时,没有需要匹配的车辆ID------------------------:'.format(j,k))
                continue
            mat2 = mat1.iloc[1:, :]
            mat2 = mat2.reset_index(drop=True).astype(int)   #因代码需要，mat1的第一行恒为0。所以为了不影响匹配率的计算，这里把第一行去除，赋值为mat2
            rate2 = (mat2.p1_ID[(mat2.p2_ID_m_list != 0)].count()) / len(mat2)  # 到达序列匹配率
            mat2.columns=[['待匹配ID','匹配结果']]
            print('------------------------0方向、{:d}车道、k={:d}min时------------------------:'.format(j,k))
            print('(1) 到达序列匹配结果为：\n{}'.format(mat2))
            mat3=mat2.copy()
            mat3['time1'] = k
            mat3['lane_id'] = j
            list_result= pd.concat([list_result, mat3], ignore_index=True)

            # --------------------------------------DTW匹配方法---------------------------------
            pick_id=mat1.p1_ID[-10:].values     
            data_t=pd.DataFrame()
            for i in pick_id:
                r=data1.loc[data1.track_id == i,:]
                data_t = pd.concat([data_t, r], ignore_index=True)
            re1=dtw_main(data_t,data_copy,time_v)
            re2=re1[['p1_ID','p2_ID_m1','p2_ID_m2']]
            re2.columns=[['待匹配ID','匹配对象1','匹配对象2']]
            print('(2) DTW匹配结果为:\n{}'.format(re2))
            re2.drop(columns=['匹配对象2'],inplace=True)
            re2['time1'] = k
            re2['lane_id'] = j
            dtw_result = pd.concat([dtw_result, re2], ignore_index=True)

            # --------------------------------------整合两种方法的输出结果---------------------------------
            for i in range(len(mat2)):
                if mat2.loc[i,'匹配结果'][0]==0:
                        mat2.iloc[i, 1] = re2.loc[i, '匹配对象1'][0]
            print('(3) 整合后的最终匹配结果为：\n{}'.format(mat2))
            mat2['time1'] = k
            mat2['lane_id'] = j
            result = pd.concat([result, mat2], ignore_index=True)
        result['direction'] = 0
        list_result['direction'] = 0
        dtw_result['direction'] = 0
    endtime = time.time()
    print('总共的时间为:', round(endtime - starttime, 2), 'secs')
    return result,list_result,dtw_result


# ===============将data1（对应3-1.csv)和data2(对应4.csv)中1方向的数据取出并拼接===============
time_v=339.2
k1 = 70
k2 = 75
match_retult1,list_match_retult1,dtw_match_retult1 = match_1(k1, k2)

# ===============将data1（对应3-1.csv)和data2(对应4.csv)中0方向的数据取出并拼接===============
time_v = 339+17+16-1
k1 = 95
k2 = 99
match_retult0,list_match_retult0,dtw_match_retult0 = match_0(k1, k2)
print("__END__")
''
#-------------------匹配率柱状图可视化所用的函数---------------------------
def match_retult_to_bardata(match_retult):
    match_retult.columns=['待匹配ID','匹配结果','time1','lane_id','direction']
    grouped = match_retult.groupby(['lane_id', 'time1'])
    match_counts = grouped['匹配结果'].apply(lambda x: (x != 0).sum())
    total_counts = grouped.size()
    match_rates = match_counts / total_counts
    match_rates_reset = match_rates.reset_index(name='match_rate')
    return match_rates_reset

def match_retult_bar(match_retult0, list_match_retult0, dtw_match_retult0, match_retult1, list_match_retult1,dtw_match_retult1):
    bardata0 = match_retult_to_bardata(match_retult0)
    list_bardata0 = match_retult_to_bardata(list_match_retult0)
    dtw_bardata0 = match_retult_to_bardata(dtw_match_retult0)

    bardata1 = match_retult_to_bardata(match_retult1)
    list_bardata1 = match_retult_to_bardata(list_match_retult1)
    dtw_bardata1 = match_retult_to_bardata(dtw_match_retult1)

    fig, axes = plt.subplots(3, 2, figsize=(20, 10))

    def set_bar_plot(ax, bardata):
        bar_labels = [f'{int(row["lane_id"])}车道,第{int(row["time1"])}分钟' for idx, row in bardata.iterrows()]
        colors = ['red' if rate != 1 else 'green' for rate in bardata['match_rate']]

        bars = ax.bar(range(len(bardata)), bardata['match_rate'], color=colors)

        for bar, rate in zip(bars, bardata['match_rate']):
            height = bar.get_height()
            # 根据匹配率设置颜色，例如：接近1为绿色，远离1为红色，但这里我们要求红蓝变化
            # 假设我们以0.5为阈值，大于0.5为蓝色，小于或等于0.5为红色
            color = 'green' if rate >= 1 else 'red'
            ax.annotate(f'{rate:.2f}',
                        xy=(bar.get_x() + bar.get_width() / 2, height),
                        xytext=(0, 3),  # 这里的3是偏移量，表示文字在条形上方的距离
                        textcoords="offset points",
                        ha='center', va='bottom',
                        color=color)  # 添加color参数来设置文字颜色
        ax.set_xlabel('车道、时间')
        ax.set_ylabel('匹配率')
        ax.set_xticks(range(len(bardata)))
        ax.set_xticklabels(bar_labels, rotation=45, ha='right', fontsize=5)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

    set_bar_plot(axes[0, 0], bardata0)
    axes[0, 0].set_title('0方向,分车道和时间，整合匹配率')
    set_bar_plot(axes[0, 1], list_bardata0)
    axes[1, 0].set_title('0方向,分车道和时间,到达序列匹配率')
    set_bar_plot(axes[0, 2], dtw_bardata0)
    axes[2, 0].set_title('0方向,分车道和时间,DTW匹配率')
    set_bar_plot(axes[1, 0], bardata1)
    axes[0, 1].set_title('1方向,分车道和时间，整合匹配率')
    set_bar_plot(axes[1, 1], list_bardata1)
    axes[1, 1].set_title('1方向,分车道和时间,到达序列匹配率')
    set_bar_plot(axes[1, 2], dtw_bardata1)
    axes[2, 1].set_title('1方向,分车道和时间,DTW匹配率')

    plt.subplots_adjust(wspace=0.4, hspace=0.5)
    plt.show()
    return
#--------------------------匹配率柱状图可视化-----------------------
match_retult_bar(match_retult0,list_match_retult0,dtw_match_retult0,match_retult1,list_match_retult1,dtw_match_retult1)



