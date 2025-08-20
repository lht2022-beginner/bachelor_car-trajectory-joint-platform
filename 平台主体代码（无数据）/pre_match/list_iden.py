# -*- coding: utf-8 -*-
"""
Created on Wed Feb  9 01:02:04 2022

@author: root
"""

import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import time

def GeneralEquation(first_x,first_y,second_x,second_y): #线性函数
    # 一般式 Ax+By+C=0
    A=second_y-first_y
    B=first_x-second_x
    C=second_x*first_y-first_x*second_y
    return A,B,C


def roll(srise):#平滑
    srise['x1']=srise['x'].rolling(window=25).mean()
    srise['y1']=srise['y'].rolling(window=25).mean()
    return srise

# def dataclean(data):#数据清洗
#     #数据滤波
#     data=data.groupby([data['track_id']]).apply(roll)     
#     data=data.dropna(axis=0)
#     #数据集计
#     data['time1']=data['time']*5 #影响到达识别
#     data['time1']=data['time1'].astype(int)
#     data=data.groupby([data['track_id'],data['time1'],data['lane_id'],data['type'],data['direction']]).mean()
#     data=data.reset_index()
#     return data


def split(x1,y1,x2,y2,x3,y3,x4,y4,data):   #根据左右机位坐标筛选出在指定范围内的数据  在

    a,b,c=GeneralEquation(x1,y1,x2,y2)         #左机位
    data['range']=a*data['x']+b*data['y']+c     #直线方程，range==0时该直线经过(x1,y1)，(x2,y2)
    plt.plot([x1,x2],[y1,y2])
    data['range1']=0
    data.loc[data['range']<0,'range1']=1        #筛选出半个平面的数据
    data1=data.loc[data['range1']==1]

    a,b,c=GeneralEquation(x3,y3,x4,y4)         #右机位
    data1['range']=a*data1['x']+b*data1['y']+c
    plt.plot([x3,x4],[y3,y4])
    data1['range1']=0
    data1.loc[data1['range']>0,'range1']=1

    data2=data1.loc[data1['range1']==1]

    #print('split前后:',len(data),',',len(data2))
    return data2


def sequence(data2):#将数据转换为该方法基础数据
    data3=data2.drop_duplicates(['track_id'])
    # data3=data2.time1.groupby([data2['track_id'],data2['lane_id'],data2['type'],data2['direction']]).mean()
    # data3=data3.reset_index()
    # data3=data3.drop_duplicates(['track_id'])
    data3=data3.sort_values(by='time1',ascending=True)
    data3=data3.drop_duplicates(['time1','lane_id','direction'])#把同一时刻到达的车辆剔除，数据层面难以分出先后 等解决
    dt=data3[['time1','lane_id','direction','track_id','speed']]
    return dt


def pick_match(lane_id,direction,dt): #dt待匹配的段
    df=dt.loc[(dt['lane_id']>=lane_id-0.5) &(dt['lane_id']<=lane_id+0.5) & (dt['direction']==direction),:]
    d=df.time1.unique()
    d1 = np.linspace(min(d), max(d),num=(max(d)-min(d)+1))
    d_df=pd.DataFrame()
    d_df['time1']=d1
    d_df['val']=0
    df=pd.merge(df,d_df,on='time1',how='outer')
    
    df=df.sort_values(by='time1',ascending=True)
    #df=df.iloc[:,:-4]
    df=df.fillna(0)
    df.loc[df['lane_id']>0,'val']=1
    return df

def se_match(mt):#匹配算法
    starttime = time.time()
    
    #match_r.clonums=['p1_ID' , 'p2_ID'] 待修改
    mat=[[0,0]]
    for i in range(1,np.size(mt[0,:])-6):
        if mt[0,i]==0:
            continue
        else:
            kk=0
            #for j in range(-3,4):    #原有代码
            for j in range(-4, 5):
                if mt[1,i+j]==0:
                    continue
                else:
                    m=[mt[0,i],mt[1,i+j]]
                    kk=1
            if kk==0 :
                m=[mt[0,i],0]
        mat.append(m)
    
    endtime = time.time()
 #   print('list总共的时间为:', round(endtime - starttime, 5),'secs')

    mat1=pd.DataFrame(mat)     
    mat1.columns=['p1_ID', 'p2_ID_m_list'] 
    return mat1

