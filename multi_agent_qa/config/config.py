# 系统核心配置
CONFIG = {
    "expert": {
        "domains": ["金融", "医疗", "教育", "法律", "营养", "体育", "数学"],
        "model_path": "./model_service/models/"
    },
    "decision": {
        "max_round": 5,
        "confidence_threshold": 0.8,
        "need_continue_threshold": 0.7
    },
    "log": {
        "level": "INFO",
        "file_path": "./logs/qa_system.log"
    }
}