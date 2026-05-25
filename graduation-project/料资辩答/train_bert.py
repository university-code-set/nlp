import os

import torch
from torch.optim import AdamW
from sklearn.metrics import accuracy_score, classification_report
from tqdm import tqdm

from data_preprocessing import load_data, setup_seed, create_dataloader
from nn import load_bert_model


setup_seed()

EPOCHS = 200
BATCH_SIZE = 16
LEARNING_RATE = 2e-6
MAX_LENGTH = 16
SAVE_DIR = "./pretrained-models/classification-bert"

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")


id2label = {
    0: "prev",
    1: "next",
    2: "repeat",
    3: "query",
}


def evaluate(model, dataloader):
    model.eval()
    total_preds = []
    total_labels = []
    with torch.no_grad():
        for batch in dataloader:
            input_ids, attention_mask, labels = [b.to(device) for b in batch]
            outputs = model(input_ids=input_ids, attention_mask=attention_mask)
            preds = torch.argmax(outputs.logits, dim=-1).cpu().numpy()
            total_preds.extend(preds)
            total_labels.extend(labels.cpu().numpy())
    report = classification_report(
        total_labels, total_preds,
        target_names=[id2label[i] for i in range(len(id2label))],
        zero_division=0
    )
    accuracy = accuracy_score(total_labels, total_preds)
    return accuracy, report


# 1. 加载数据
train_texts, val_texts, train_labels, val_labels = load_data()

# 2. 加载模型和分词器
model, tokenizer = load_bert_model()
model.to(device)

# 3. 编码数据
train_inputs = tokenizer(
    train_texts,
    truncation=True,
    padding=True,
    max_length=MAX_LENGTH,
    return_tensors="pt"
)
val_inputs = tokenizer(
    val_texts,
    truncation=True,
    padding=True,
    max_length=MAX_LENGTH,
    return_tensors="pt"
)

# 4. 创建 DataLoader
train_loader = create_dataloader(train_inputs, train_labels)
val_loader = create_dataloader(val_inputs, val_labels, batch_size=BATCH_SIZE * 2)

# 5. 优化器
optimizer = AdamW(model.parameters(), lr=LEARNING_RATE)

# 6. 训练循环
best_val_acc = 0.7
for epoch in range(EPOCHS):
    model.train()
    total_loss = 0
    progress_bar = tqdm(train_loader, desc=f"Epoch {epoch + 1}/{EPOCHS}")
    for batch in progress_bar:
        optimizer.zero_grad()
        input_ids, attention_mask, labels = [b.to(device) for b in batch]
        outputs = model(
            input_ids=input_ids,
            attention_mask=attention_mask,
            labels=labels
        )
        loss = outputs.loss
        loss.backward()
        optimizer.step()
        total_loss += loss.item()
        progress_bar.set_postfix(loss=loss.item())

    avg_train_loss = total_loss / len(train_loader)
    val_acc, val_report = evaluate(model, val_loader)
    print(f"Epoch {epoch + 1} - Train Loss: {avg_train_loss:.4f}, Val Acc: {val_acc:.4f}")
    print("Classification Report:\n", val_report)

    # 7. 保存最佳模型
    if val_acc > best_val_acc:
        best_val_acc = val_acc
        model.save_pretrained(SAVE_DIR)
        tokenizer.save_pretrained(SAVE_DIR)
        print(f"✅ New best model saved with Val Acc: {val_acc:.4f}")

    if os.path.exists("stop.txt"):
        break

print(f"✅ Training finished. Best validation accuracy: {best_val_acc:.4f}")


# 绘制曲线
# import re
# import matplotlib.pyplot as plt

# with open("./bert-train-log.txt", "r", encoding="utf-8") as f:
#     content = f.read()

# result = re.findall(r"Epoch \d+ - Train Loss: (.*?), Val Acc: (.*?)\n", content)

# train_losses = []
# val_accs = []

# for item in result:
#     train_losses.append(float(item[0]))
#     val_accs.append(float(item[1]))

# # 创建epoch序列（从1开始）
# epochs = list(range(1, len(train_losses) + 1))

# # 创建子图
# fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))

# # 绘制训练损失
# line1 = ax1.plot(epochs, train_losses, color='red', marker='o', linewidth=2)
# ax1.set_title('Training Loss')
# ax1.set_xlabel('Epoch')
# ax1.set_ylabel('Loss')
# ax1.grid(True, linestyle='--', alpha=0.7)
# ax1.set_xticks(epochs)

# # 在训练损失曲线上添加数值标签
# for i, (epoch, value) in enumerate(zip(epochs, train_losses)):
#     ax1.annotate(f'{value:.3f}', 
#                 xy=(epoch, value), 
#                 xytext=(5, 5), 
#                 textcoords='offset points',
#                 fontsize=9,
#                 bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))

# # 绘制验证准确率
# line2 = ax2.plot(epochs, val_accs, color='blue', marker='s', linewidth=2)
# ax2.set_title('Validation Accuracy')
# ax2.set_xlabel('Epoch')
# ax2.set_ylabel('Accuracy')
# ax2.grid(True, linestyle='--', alpha=0.7)
# ax2.set_xticks(epochs)

# # 在验证准确率曲线上添加数值标签
# for i, (epoch, value) in enumerate(zip(epochs, val_accs)):
#     ax2.annotate(f'{value:.3f}', 
#                 xy=(epoch, value), 
#                 xytext=(5, 5), 
#                 textcoords='offset points',
#                 fontsize=9,
#                 bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))

# plt.tight_layout()
# plt.show()
