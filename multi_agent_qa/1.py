import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import fetch_california_housing
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.metrics import mean_squared_error, r2_score
import pandas as pd

# 解决中文显示问题
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

# 1. 加载数据
housing = fetch_california_housing()
X = housing.data
y = housing.target
feature_names = housing.feature_names

# 单特征（MedInc）和多特征划分
X_single = X[:, [0]]
X_multi = X

# 训练集测试集7:3划分
X_train_single, X_test_single, y_train, y_test = train_test_split(X_single, y, test_size=0.3, random_state=42)
X_train_multi, X_test_multi, _, _ = train_test_split(X_multi, y, test_size=0.3, random_state=42)

# 2. 定义模型
models = {
    'Linear Regression': LinearRegression(),
    'Ridge Regression': Ridge(alpha=1.0),
    'Lasso Regression': Lasso(alpha=0.1)
}

# 3. 训练并绘图
fig, axes = plt.subplots(3, 2, figsize=(15, 12))
fig.suptitle('房价预测：真实值 vs 预测值（前100个测试样本）', fontsize=16)
results = []

for i, (model_name, model) in enumerate(models.items()):
    # 单特征训练
    model.fit(X_train_single, y_train)
    y_pred_single = model.predict(X_test_single)

    # 多特征训练
    model.fit(X_train_multi, y_train)
    y_pred_multi = model.predict(X_test_multi)

    # 记录结果
    results.append({
        '分类算法': model_name.split()[0],
        '算法参数': '默认',
        '输入特征个数': 1,
        '输入特征名称': ['MedInc'],
        '模型的系数和偏置': f'coef={model.coef_[0]:.4f}, intercept={model.intercept_:.4f}',
        '测试集的均方误差MSE': mean_squared_error(y_test, y_pred_single),
        '测试集的R2': r2_score(y_test, y_pred_single)
    })
    results.append({
        '分类算法': model_name.split()[0],
        '算法参数': '默认',
        '输入特征个数': 8,
        '输入特征名称': feature_names,
        '模型的系数和偏置': f'coef={model.coef_}, intercept={model.intercept_:.4f}',
        '测试集的均方误差MSE': mean_squared_error(y_test, y_pred_multi),
        '测试集的R2': r2_score(y_test, y_pred_multi)
    })

    # 绘图
    axes[i, 0].plot(range(100), y_test[:100], 'o-', color='blue', label='真实房价', markersize=4)
    axes[i, 0].plot(range(100), y_pred_single[:100], 's-', color='red', label='预测房价', markersize=4)
    axes[i, 0].set_title(f'{model_name} - 单特征（MedInc）预测结果')
    axes[i, 0].set_xlabel('样本序号')
    axes[i, 0].set_ylabel('房价（单位：10万美元）')
    axes[i, 0].legend()
    axes[i, 0].grid(True, alpha=0.3)

    axes[i, 1].plot(range(100), y_test[:100], 'o-', color='blue', label='真实房价', markersize=4)
    axes[i, 1].plot(range(100), y_pred_multi[:100], 's-', color='red', label='预测房价', markersize=4)
    axes[i, 1].set_title(f'{model_name} - 多特征预测结果')
    axes[i, 1].set_xlabel('样本序号')
    axes[i, 1].set_ylabel('房价（单位：10万美元）')
    axes[i, 1].legend()
    axes[i, 1].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('房价预测对比图.png', dpi=300, bbox_inches='tight')
plt.show()

# 输出表格
results_df = pd.DataFrame(results)
print("\n表1 房价预测结果")
print("=" * 100)
print(results_df.to_string(index=False))