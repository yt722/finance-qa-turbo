from huggingface_hub import snapshot_download
import os

os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"

model_configs = [
    # 已成功下载的保持不变
    {
        "domain": "finance",
        "model_name": "uer/roberta-base-finetuned-chinanews-chinese",
        "save_path": "./model_service/models/finance_qa_model"
    },
    {
        "domain": "education",
        "model_name": "clue/roberta_chinese_base",
        "save_path": "./model_service/models/education_qa_model"
    },
    {
        "domain": "nutrition",
        "model_name": "hfl/chinese-roberta-wwm-ext",
        "save_path": "./model_service/models/nutrition_qa_model"
    },
    {
        "domain": "sports",
        "model_name": "hfl/chinese-roberta-wwm-ext",
        "save_path": "./model_service/models/sports_qa_model"
    },
    # ========== 替换为可公开访问的模型 ==========
    {
        "domain": "medical",
        "model_name": "hfl/chinese-roberta-wwm-ext",  # 通用中文模型替代医疗专用模型
        "save_path": "./model_service/models/medical_qa_model"
    },
    {
        "domain": "law",
        "model_name": "hfl/chinese-roberta-wwm-ext",  # 通用中文模型替代法律专用模型
        "save_path": "./model_service/models/law_qa_model"
    },
    {
        "domain": "math",
        "model_name": "hfl/chinese-roberta-wwm-ext",  # 通用中文模型替代数学专用模型
        "save_path": "./model_service/models/math_qa_model"
    }
]

for config in model_configs:
    print(f"开始下载 {config['domain']} 模型...")
    try:
        snapshot_download(
            repo_id=config["model_name"],
            local_dir=config["save_path"],
            resume_download=True
        )
        print(f"{config['domain']} 模型下载完成！")
    except Exception as e:
        print(f"{config['domain']} 模型下载失败：{str(e)}")
        continue