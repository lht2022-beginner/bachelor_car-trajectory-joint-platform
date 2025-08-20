
video_types = ['.mp4', '.mkv', '.MOV', '.avi']

path='c:/users/李昊曈/desktop/jiaoke_guijipinjie/前处理/非常态事件仿真视频.mp4'
print(any(path.endswith(ext) for ext in video_types))