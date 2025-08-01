1. 下载数据集备用
   https://github.com/XinyiYing/RGBT-Tiny

2. 执行 `python project_manager.py --unpack my_project.json` 解包必要文件
   
3. 执行 `python project_manager.py --create`
   
4. 生成项目代码文件夹结构
```
multimodal_fusion/  # 项目根目录
├── data/  # 数据相关模块（加载、预处理、格式转换）
│   ├── __init__.py  # 包初始化
│   ├── loader.py  # 数据集加载器（读取图像、标注、时间戳）
│   ├── preprocessor.py  # 数据预处理（图像对齐、特征筛选、坐标转换）
│   └── converter.py  # 格式转换（标注格式转特征掩码、图像转灰度等）
│
├── algorithm/  # 核心算法模块（融合方案A的实现）
│   ├── __init__.py
│   ├── visual_odometry.py  # 视觉里程计（双模态特征匹配、位姿计算）
│   ├── motion_model.py  # 运动模型（模拟IMU，预测位姿）
│   ├── ekf_filter.py  # EKF滤波（融合视觉与运动模型）
│   └── optimizer.py  # 滑动窗口优化（可选，基于gtsam进一步修正轨迹）
│
├── evaluation/  # 评估与可视化模块
│   ├── __init__.py
│   ├── metrics.py  # 评估指标（轨迹误差、平滑度、匹配稳定性）
│   └── visualizer.py  # 可视化（轨迹绘制、特征匹配展示、误差曲线）
│
├── config/  # 配置文件
│   ├── params.yaml  # 算法参数（如EKF噪声协方差、特征匹配阈值）
│   └── paths.yaml  # 路径配置（数据集路径、输出结果路径）
│
├── utils/  # 工具函数
│   ├── __init__.py
│   ├── geometry.py  # 几何计算（旋转矩阵、欧拉角转换、本质矩阵分解）
│   ├── file_io.py  # 文件操作（读取XML/JSON标注、保存轨迹结果）
│   └── timer.py  # 计时工具（评估算法实时性）
│
├── results/  # 输出结果（自动生成）
│   ├── trajectories/  # 保存各方案的轨迹文件（TUM格式，用于evo评估）
│   ├── plots/  # 保存可视化图像（轨迹对比图、误差曲线）
│   └── logs/  # 保存运行日志（参数、评估指标）
├── dataset/  # 数据集
|   ├── annotations_coco/
|   ├── annotations_voc/
|   ├── data_split/
|   ├── images/
│
├── main.py  # 主程序（串联各模块，执行完整流程）
└── requirements.txt  # 依赖库列表
```

5. 执行 `python -m venv venv` 创建虚拟环境，并激活
   
6. 执行 `pip install -r multimodal_fusion/requirements.txt` 安装依赖
   
7. 将下载好的数据集解压到 `multimodal_fusion/dataset/` 目录下
   
8. 切换工作目录， `cd multimodal_fusion`
   
9.  执行 `python main.py`

10. 执行上一个步骤后，最后一行日志是 `轨迹对比图已保存至 results/plots`