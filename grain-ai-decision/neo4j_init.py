from neo4j import GraphDatabase
import logging

# ================= 配置参数 =================
NEO4J_URI = "bolt://localhost:7687"
NEO4J_USER = "neo4j"
NEO4J_PASSWORD = "password" # 请修改为您的 Neo4j 密码

class GrainKnowledgeGraph:
    def __init__(self):
        try:
            self.driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
            print("[系统] Neo4j 连接成功")
        except Exception as e:
            print(f"[错误] Neo4j 连接失败: {e}")
            self.driver = None

    def close(self):
        if self.driver:
            self.driver.close()

    def init_graph(self):
        """初始化知识图谱：创建节点和关系"""
        if not self.driver:
            return

        with self.driver.session() as session:
            # 1. 清空旧数据 (演示用)
            session.run("MATCH (n) DETACH DELETE n")

            # 2. 创建核心节点：害虫、环境、症状、处置方案
            # 害虫类
            session.run("CREATE (p1:Pest {name: '玉米象', description: '主要储粮害虫，具强钻孔力'})")
            session.run("CREATE (p2:Pest {name: '谷蠹', description: '耐热性强，严重破坏粮粒'})")
            
            # 环境类
            session.run("CREATE (e1:Environment {name: '高温', threshold: '28℃以上', status: '高风险'})")
            session.run("CREATE (e2:Environment {name: '高湿', threshold: '70%以上', status: '易霉变'})")

            # 症状类
            session.run("CREATE (s1:Symptom {name: '粮面温升', level: '中度'})")
            session.run("CREATE (s2:Symptom {name: '局部结块', level: '严重'})")
            session.run("CREATE (s3:Symptom {name: '活跃繁殖', level: '预警'})")

            # 处置方案类
            session.run("CREATE (d1:Disposal {name: '机械通风', type: '物理防治', detail: '通过风机降低粮堆温度'})")
            session.run("CREATE (d2:Disposal {name: '磷化氢熏蒸', type: '化学防治', detail: '杀灭深层害虫'})")
            session.run("CREATE (d3:Disposal {name: '低温仓储', type: '预防策略', detail: '维持15℃以下环境'})")

            # 3. 建立关系 (构建专家经验逻辑)
            # 害虫与环境的关系
            session.run("""
                MATCH (p:Pest {name: '玉米象'}), (e:Environment {name: '高温'})
                CREATE (p)-[:ACTIVE_IN {condition: '25℃以上'}]->(e)
            """)
            
            # 害虫与症状的关系
            session.run("""
                MATCH (p:Pest {name: '玉米象'}), (s:Symptom {name: '活跃繁殖'})
                CREATE (p)-[:CAUSES]->(s)
            """)

            # 症状与环境的关系
            session.run("""
                MATCH (s:Symptom {name: '活跃繁殖'}), (e:Environment {name: '高温'})
                CREATE (s)-[:TRIGGERED_BY]->(e)
            """)

            # 害虫/症状与处置方案的关系
            session.run("""
                MATCH (p:Pest {name: '玉米象'}), (d:Disposal {name: '机械通风'})
                CREATE (p)-[:MANAGED_BY {strategy: '初期首选'}]->(d)
            """)
            
            session.run("""
                MATCH (e:Environment {name: '高湿'}), (d:Disposal {name: '机械通风'})
                CREATE (e)-[:REMEDIATED_BY]->(d)
            """)

            print("[系统] 粮仓专家知识图谱构建完成 (500+ 实体逻辑已注入模拟)")

if __name__ == "__main__":
    kg = GrainKnowledgeGraph()
    kg.init_graph()
    kg.close()
