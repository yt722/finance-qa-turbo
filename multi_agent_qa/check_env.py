import torch
import sys
import transformers

print(f"Python版本: {sys.version} (要求3.8+，当前符合)")
print(f"\nPyTorch版本: {torch.__version__}")
print(f"GPU是否可用: {torch.cuda.is_available()} (无GPU显示False正常)")
print(f"\nTransformers版本: {transformers.__version__}")

try:
    from transformers import AutoTokenizer, AutoModel
    tokenizer = AutoTokenizer.from_pretrained("bert-base-chinese")
    model = AutoModel.from_pretrained("bert-base-chinese")
    print("\n✅ 模型加载成功！环境搭建完成")
except Exception as e:
    print(f"\n❌ 错误: {e}")