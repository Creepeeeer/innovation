import os
import sys
import time
import traci
# print(os.environ)
# print(os.environ.get("SUMO_HOME"))
if 'SUMO_HOME' in os.environ:
    tools = os.path.join(os.environ['SUMO_HOME'], 'tools')
    sys.path.append(tools)
    # print(sys.path)
    # print('SUMO_HOME is In Environment!')
else:
    sys.exit("please declare environment variable 'SUMO_HOME'")
# print(tools)
from sumolib import checkBinary

class Sim(object):
    def __init__(self, sumo_config, GUI=True):
        self.sumo_config = sumo_config  # sumo config 文件
        self.launch_env_flag = False
        self.GUI = GUI

    def launchEnv(self):
        """开始模拟(通过traci来获得其中数据)
        """
        if self.GUI:
            sumo_gui = 'sumo-gui'
        else:
            sumo_gui = 'sumo'

        traci.start([
            sumo_gui,
            "-c", self.sumo_config, "--start"
            ])  # "-v" 显示仿真详细信息
        self.launch_env_flag = True

    def close(self):
        """关闭实验环境
        """
        traci.close()
        self.launch_env_flag = False
        sys.stdout.flush()

    def reset(self):
        """关闭当前环境, 并开启一个新的环境
        """
        self.close()
        self.launchEnv()

    def step(self):
        """一直进行仿真，直到结束
        """
        steps = 0
        assert self.launch_env_flag
        i=0
        while traci.simulation.getMinExpectedNumber() > 0:  # 当路网里面还有车。traci.simulation.getMinExpectedNumber() 函数获取当前正在活动的车辆以及准备活动的车辆数。表示路网中车辆数。如果车辆数为 0，说明所有车辆已经离开路网。仿真可以停止了。
            try:
                traci.simulationStep()  # traci.simulationStep()函数可以使整个仿真向后运行1s
            except:
                break
            steps = steps + 1
            ++i
            if i==4:
                break
            time.sleep(0.1)
        # print(steps)

    def runSim(self):
        """开始模拟
        """
        self.launchEnv()  # 初始化环境
        self.step()  # 进行模拟
        self.close()  # 关闭环境


def runu(ins):
    sumo_config = "D:\\Study\\college_com\\中期展示成果\\store_dector/helloWorld.sumocfg"
    sumo_sim = Sim(sumo_config)
    sumo_sim.runSim()

if __name__ == '__main__':
    runu('111')
    pass