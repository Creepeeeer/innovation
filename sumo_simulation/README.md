# SUMO仿真环境 - 北京交通大学南门

## 生成的文件
- `北京交通大学南门.net.xml` - 路网文件
- `vehicles.rou.xml` - 车辆文件
- `simulation.sumocfg` - 配置文件

## 运行仿真

### 使用GUI运行（推荐）:
```bash
sumo-gui simulation.sumocfg
```

### 使用命令行运行:
```bash
sumo -c simulation.sumocfg
```

## 故障排除

如果看不到车辆，请检查：
1. 车辆文件中的边ID是否与路网文件匹配
2. 在sumo-gui中查看错误信息
3. 使用netedit工具查看路网结构

祝您仿真愉快！
