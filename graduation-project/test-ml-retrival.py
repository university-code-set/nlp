import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_recall_curve, f1_score
from sklearn.model_selection import train_test_split
import matplotlib.pyplot as plt

# ==========================================
# 1. 读取数据并生成标签
# ==========================================
file_path = './evaluations/retrieval_eval_qwen3-embed-8B.csv' # 确保文件名正确

try:
    df = pd.read_csv(file_path)
    print(f"成功读取 {len(df)} 条数据。")
    
    # 核心步骤：通过比对 ID 生成二分类标签 y
    # 如果 正确ID == 预测ID，则为 1 (正样本)，否则为 0 (负样本)
    df['label'] = (df['criterion'] == df['prediction']).astype(int)
    
    # 检查数据分布
    pos_count = df['label'].sum()
    neg_count = len(df) - pos_count
    print(f"正样本 (检索正确): {pos_count} 条")
    print(f"负样本 (检索错误): {neg_count} 条")
    
    if neg_count == 0:
        print("警告：没有负样本！这意味着所有记录的检索结果都是正确的。")
        print("这通常是因为只记录了成功的案例，或者阈值已经过滤掉了错误案例。")
        print("如果没有负样本，逻辑回归无法学习区分边界。请确认数据完整性。")
        # 如果没有负样本，代码将无法继续有效运行，这里为了演示不强制退出
    
    # 准备特征 X (分数) 和 标签 y
    # 注意：dropna() 是为了防止有空值报错
    data_clean = df.dropna(subset=['score', 'label'])
    X = data_clean['score'].values.reshape(-1, 1)
    y = data_clean['label'].values

except FileNotFoundError:
    print(f"错误：找不到文件 {file_path}")
    # 生成模拟数据用于演示代码逻辑 (实际运行时请注释掉这块)
    print("正在生成模拟数据演示...")
    np.random.seed(42)
    # 模拟：正确的一般分数高，错误的一般分数低，但有重叠
    scores_correct = np.random.normal(0.75, 0.1, 100)
    scores_wrong = np.random.normal(0.55, 0.15, 100)
    X = np.concatenate([scores_correct, scores_wrong]).reshape(-1, 1)
    X = np.clip(X, 0, 1)
    y = np.array([1]*100 + [0]*100)
    data_clean = pd.DataFrame({'score': X.ravel(), 'label': y})

# ==========================================
# 2. 划分训练集和测试集
# ==========================================
# stratify=y 保证训练集和测试集中正负样本比例一致
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42, stratify=y)

# ==========================================
# 3. 训练逻辑回归模型
# ==========================================
clf = LogisticRegression()
clf.fit(X_train, y_train)

# 预测概率
y_probs = clf.predict_proba(X_test)[:, 1]

# ==========================================
# 4. 寻找最佳阈值 (F1-Score 最大化)
# ==========================================
precisions, recalls, thresholds = precision_recall_curve(y_test, y_probs)
f1_scores = 2 * (precisions * recalls) / (precisions + recalls + 1e-8)

best_idx = np.argmax(f1_scores)
best_threshold = thresholds[best_idx]
max_f1 = f1_scores[best_idx]

print("\n" + "="*30)
print("=== 阈值优化结果 ===")
print(f"最佳概率阈值: {best_threshold:.4f}")
print(f"最大 F1-Score: {max_f1:.4f}")
print("="*30)


# 1. 获取模型参数
w = clf.coef_[0][0]  # 权重
b = clf.intercept_[0] # 偏置

# 2. 目标概率
target_prob = best_threshold

# 3. 反推原始分数 (根据 Sigmoid 逆运算)
# P = 1 / (1 + e^-(wx+b))  =>  wx+b = ln(P/(1-P))
# score = (ln(P/(1-P)) - b) / w
import math
log_odds = math.log(target_prob / (1 - target_prob))
real_threshold = (log_odds - b) / w

print(f"=== 最终执行阈值 ===")
print(f"逻辑回归最佳概率阈值：{target_prob}")
print(f"对应的原始相似度阈值应设置为：{real_threshold:.4f}")


# ==========================================
# 5. 绘图
# ==========================================
plt.figure(figsize=(10, 6))
plt.plot(thresholds, f1_scores[:-1], label='F1-Score Curve', color='b', linewidth=2)
plt.scatter([best_threshold], [max_f1], color='red', zorder=5, s=100, label=f'Optimal (T={best_threshold:.2f})')
plt.axvline(x=best_threshold, color='r', linestyle='--', alpha=0.5)

plt.title('Threshold Optimization based on Retrieval Accuracy (ID Matching)', fontsize=14)
plt.xlabel('Calibrated Probability Threshold', fontsize=12)
plt.ylabel('F1-Score', fontsize=12)
plt.legend(fontsize=11)
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('threshold_optimization_id_based.png', dpi=300)
print("\n图表已保存为 'threshold_optimization_id_based.png'")
plt.show()