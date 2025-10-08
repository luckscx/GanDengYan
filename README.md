# 干瞪眼游戏 (GanDengYan)

一个完整的干瞪眼扑克牌游戏实现，包含AI策略系统和概率仿真分析。

## 项目特性

- 🎮 完整的干瞪眼游戏规则实现
- 🤖 多种AI策略算法
- 📊 概率仿真和数据分析
- 🧪 完整的测试覆盖
- 📈 策略性能对比分析

## 快速开始

### 环境要求

- Python 3.11+
- uv (推荐) 或 pip

### 安装

```bash
# 使用uv (推荐)
uv sync

# 或使用pip
pip install -e .
```

### 运行测试

```bash
# 使用uv
uv run pytest

# 或使用pip
pytest
```

## 项目结构

```
src/
├── game/          # 游戏核心模块
├── strategy/      # AI策略模块
└── simulation/    # 概率仿真模块
tests/             # 测试文件
```

## 开发

### 代码格式化

```bash
uv run black src tests
uv run isort src tests
```

### 类型检查

```bash
uv run mypy src
```

### 代码检查

```bash
uv run flake8 src tests
```

## 许可证

MIT License
