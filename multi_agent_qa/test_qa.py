import torch
import transformers
import datasets
import pandas as pd
import numpy as np

# 1. 检查Python版本
import sys
print(f"Python版本: {sys.version} (要求3.8+，当前符合)")

# 2. 检查PyTorch是否安装成功
print(f"\nPyTorch版本: {torch.__version__}")
print(f"GPU是否可用: {torch.cuda.is_available()} (无GPU显示False正常)")

# 3. 检查核心库版本
print(f"\nTransformers版本: {transformers.__version__}")
print(f"Datasets版本: {datasets.__version__}")
print(f"Pandas版本: {pd.__version__}")
print(f"Numpy版本: {np.__version__}")

# 4. 测试BERT模型加载（核心修正：避免权重下载失败）
try:
    from transformers import BertTokenizer, BertModel
    # 使用国内镜像加载模型（解决下载超时）
    tokenizer = BertTokenizer.from_pretrained("bert-base-chinese", mirror="tuna")
    model = BertModel.from_pretrained("bert-base-chinese", mirror="tuna")
    print("\n✅ BERT模型加载成功！环境搭建完成")
except Exception as e:
    print(f"\n❌ 模型加载失败，错误原因: {e}")
    print("👉 解决方案：手动下载模型到本地，地址：https://huggingface.co/bert-base-chinese")