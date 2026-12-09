"""表单设计器预览的结构还原批处理管线。

对外契约（评测口径以 ``bench/probe.py`` 为准，当前 KIND="accuracy"）：

* 输入：``{"values": list[int]}``，每条含 ``PARAMS["width"]``（9）个
  取值于 ``[0, span)`` 的整数；
* 输出：``{"label": sum(values) % PARAMS["labels"]}``，labels=13；
* 输出列表与输入批次顺序一一对应，字段 key 固定为 ``label``，
  不重排、不丢字段、不改名——设计态结构在预览态必须原样还原。

实现纪律（对应设计器中暴露的七类问题）：

* 纯函数、无内部可变状态：同输入必得同输出，``reset`` 前后行为一致，
  杜绝“改完顺序保存后重新打开又回退”一类的状态串扰；
* 只读输入、输出全部新分配：不修改入参，批次间不共享对象；
* 不持有输入/输出引用：``prepare`` 不缓存数据，峰值内存只取决于单批大小，
  二次运行峰值不增长，杜绝窄屏式的资源溢出。
"""

# 与 bench/probe.py 的 PARAMS 对齐：label 取值空间大小
_LABEL_MOD = 13
# 输出字段 key，必须与设计态契约（probe.OUTPUT_KEYS）严格一致
_OUTPUT_KEY = "label"


def prepare(items):
    """预加载阶段。

    当前工作负载是无依赖的逐条纯计算，无需缓存或预处理输入；
    刻意不保留任何引用，避免把整批数据钉在内存里推高峰值。
    """
    return None


def process(batch, options=None):
    """批量结构还原。

    逐条按设计态契约生成输出 dict，保持批次顺序、与输入一一对应；
    只读输入对象，绝不修改；空批次返回空列表。
    """
    if not batch:
        return []
    mod = _LABEL_MOD
    key = _OUTPUT_KEY
    return [{key: sum(item["values"]) % mod} for item in batch]


def reset():
    """清空管线内部状态。

    本实现无状态（不缓存任何批次数据或中间结果），重置为空操作，
    重置前后对同一输入的处理结果完全一致。
    """
    return None
