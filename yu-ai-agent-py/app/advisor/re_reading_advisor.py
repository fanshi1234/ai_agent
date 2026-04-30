"""
重读增强器

通过让 AI 重新阅读问题来提高推理能力
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple
from loguru import logger
import re


@dataclass(frozen=True)
class ComplexityConfig:
    """复杂度检测配置"""
    enabled: bool = True
    
    # 长度阈值
    min_chars: int = 120              # 超过该字符数认为“偏复杂”
    min_tokens: int = 40               # 超过该 token 数认为“偏复杂”
    min_sentences: int = 3             # 超过该句子数认为“偏复杂”
    min_newlines: int = 2              # 超过该换行数认为“偏复杂”
    
    # 关键词配置
    multi_task_keywords: Tuple[str, ...] = (
        "同时", "并且", "另外", "以及", "分别", "对比", "总结", "解释", "举例", "改写", "生成", "翻译", "评估"
    )
    high_cognitive_keywords: Tuple[str, ...] = (
        "推导", "证明", "优化", "架构", "设计", "权衡", "边界条件", "异常", "性能", "复杂度", "鲁棒"
    )
    constraint_keywords: Tuple[str, ...] = (
        "必须", "不得", "仅", "至少", "最多", "兼容", "遵循", "格式要求", "输出模板"
    )
    
    # 结构信号
    structure_patterns: Tuple[str, ...] = (
        r"^\s*[-*•]\s+",  # 列表
        r"^\s*\d+[.)]\s+",  # 编号
        r"```",  # 代码块
        r"```json",  # JSON
        r"```yaml",  # YAML
        r"```sql",  # SQL
        r"```regex",  # 正则
        r"\\|.*\\|",  # 表格
    )
    
    # 外部上下文引用
    external_context_keywords: Tuple[str, ...] = (
        "基于上述", "参考附件", "根据文档", "对这段代码"
    )
    
    # 不确定性词汇
    uncertainty_keywords: Tuple[str, ...] = (
        "这个", "那个", "如上", "同前", "照旧", "未知", "待定", "不确定", "可能"
    )
    
    # 权重配置
    weight_length: float = 0.3
    weight_keywords: float = 0.3
    weight_structure: float = 0.2
    weight_uncertainty: float = 0.1
    weight_multistep: float = 0.1
    
    # 阈值
    threshold_complex: float = 0.5
    
    # 强制规则阈值
    min_multi_task: int = 1
    min_constraints: int = 2


@dataclass(frozen=True)
class ReReadingConfig:
    """重读增强配置"""
    enabled: bool = True
    
    # 标记键
    enhanced_key: str = "_re2_enhanced"
    enhance_version: str = "v1"
    enhance_type_key: str = "_re2_enhance_type"
    
    # 查询存储键
    raw_query_key: str = "raw_query"
    enhanced_query_key: str = "enhanced_query"
    rag_query_key: str = "rag_query"
    query_fingerprint_key: str = "query_fingerprint"
    detector_reasons_key: str = "detector_reasons"
    
    # 增强参数
    max_echo_chars: int = 800
    prefer_messages: bool = True
    
    # 系统消息模板
    system_template: str = """
你将解决一个复杂问题。请按照以下步骤处理：

1. 任务拆解：用 2-6 条列出需要完成的具体任务
2. 需求回显：用一段话复述用户的核心目标和约束条件
3. 风险评估：识别可能的信息缺口或不确定性
4. 解决方案：基于现有信息提供详细、可执行的方案
5. 输出格式：确保输出结构清晰，包含步骤、结果和注意事项

重要要求：
- 不要编造外部信息
- 如果信息不足，列出需要补全的点，但尽量基于最小假设继续
- 确保回答满足所有明确的约束条件
- 提供详细的推理过程
"""
    
    # Prompt 包装模板
    prompt_template: str = """
你将解决一个复杂问题。

步骤：
1. 用 2-6 条列出任务拆解
2. 用一段话回显需求与约束（不得新增未给定事实）
3. 若信息不足：列出缺口，并基于最小假设继续给出可执行方案
4. 最后按指定格式输出（含步骤/结果/注意事项）

用户原始输入如下：<<<RAW>>>
{raw_input}
<<<RAW>>>
"""


class ReReadingAdvisor:
    """
    重读增强器（Re2 - Read the question again）
    
    在 AI 回答问题前，强制它重新阅读问题
    可以提高复杂问题的回答准确性
    """
    
    def __init__(
        self, 
        complexity_cfg: Optional[ComplexityConfig] = None,
        reread_cfg: Optional[ReReadingConfig] = None
    ):
        """
        初始化重读增强器
        
        Args:
            complexity_cfg: 复杂度检测配置
            reread_cfg: 重读增强配置
        """
        self.complexity_cfg = complexity_cfg or ComplexityConfig()
        self.reread_cfg = reread_cfg or ReReadingConfig()
        
        # 编译正则表达式
        self._structure_patterns = [
            re.compile(pattern, re.MULTILINE)
            for pattern in self.complexity_cfg.structure_patterns
        ]
    
    def _extract_user_text(self, request: Dict[str, Any]) -> str:
        """
        提取用户输入文本
        
        Args:
            request: AI 请求对象
            
        Returns:
            用户输入文本
        """
        # 从 prompt 字段提取
        for k in ("prompt", "query", "input"):
            v = request.get(k)
            if isinstance(v, str) and v.strip():
                return v.strip()
        
        # 从 messages 字段提取
        msgs = request.get("messages")
        if isinstance(msgs, list):
            for m in reversed(msgs):
                if isinstance(m, dict) and m.get("role") == "user":
                    c = m.get("content")
                    if isinstance(c, str) and c.strip():
                        return c.strip()
        
        return ""
    
    def _calculate_complexity(self, text: str) -> Tuple[bool, float, List[str]]:
        """
        计算文本复杂度
        
        Args:
            text: 输入文本
            
        Returns:
            (is_complex, score, reasons)
        """
        if not self.complexity_cfg.enabled:
            return True, 1.0, ["complexity_gate_disabled"]
        
        reasons = []
        score = 0.0
        
        # 1. 长度信号
        char_len = len(text)
        token_len = len(text.split())  # 简单 token 计数
        sentence_cnt = len(re.split(r'[。！？.!?]', text))
        newline_cnt = text.count('\n')
        
        len_score = 0.0
        if char_len >= self.complexity_cfg.min_chars:
            len_score += 0.3
            reasons.append(f"char_len={char_len}")
        if token_len >= self.complexity_cfg.min_tokens:
            len_score += 0.3
            reasons.append(f"token_len={token_len}")
        if sentence_cnt >= self.complexity_cfg.min_sentences:
            len_score += 0.2
            reasons.append(f"sentence_cnt={sentence_cnt}")
        if newline_cnt >= self.complexity_cfg.min_newlines:
            len_score += 0.2
            reasons.append(f"newline_cnt={newline_cnt}")
        score += len_score * self.complexity_cfg.weight_length
        
        # 2. 关键词信号
        kw_score = 0.0
        
        # 多任务关键词
        multi_task_hits = []
        for kw in self.complexity_cfg.multi_task_keywords:
            if kw in text:
                multi_task_hits.append(kw)
        if multi_task_hits:
            kw_score += 0.4
            reasons.append(f"multi_task={multi_task_hits}")
        
        # 高认知负载关键词
        high_cog_hits = []
        for kw in self.complexity_cfg.high_cognitive_keywords:
            if kw in text:
                high_cog_hits.append(kw)
        if high_cog_hits:
            kw_score += 0.3
            reasons.append(f"high_cognitive={high_cog_hits}")
        
        # 约束关键词
        constraint_hits = []
        for kw in self.complexity_cfg.constraint_keywords:
            if kw in text:
                constraint_hits.append(kw)
        if constraint_hits:
            kw_score += 0.3
            reasons.append(f"constraints={constraint_hits}")
        
        score += kw_score * self.complexity_cfg.weight_keywords
        
        # 3. 结构信号
        struct_score = 0.0
        struct_hits = []
        for pattern in self._structure_patterns:
            if pattern.search(text):
                struct_hits.append(pattern.pattern[:20] + "...")
        if struct_hits:
            struct_score = 1.0
            reasons.append(f"structure={struct_hits}")
        score += struct_score * self.complexity_cfg.weight_structure
        
        # 4. 外部上下文引用
        external_hits = []
        for kw in self.complexity_cfg.external_context_keywords:
            if kw in text:
                external_hits.append(kw)
        if external_hits:
            score += 0.1
            reasons.append(f"external_context={external_hits}")
        
        # 5. 不确定性信号
        unc_score = 0.0
        unc_hits = []
        for kw in self.complexity_cfg.uncertainty_keywords:
            if kw in text:
                unc_hits.append(kw)
        if unc_hits:
            unc_score = min(len(unc_hits) / 3, 1.0)
            reasons.append(f"uncertainty={unc_hits}")
        score += unc_score * self.complexity_cfg.weight_uncertainty
        
        # 6. 多步骤任务信号
        multistep_score = 0.0
        if len(multi_task_hits) >= self.complexity_cfg.min_multi_task:
            multistep_score = 1.0
            reasons.append("multi_step_task")
        score += multistep_score * self.complexity_cfg.weight_multistep
        
        # 强制规则
        # 只要出现“多任务 + 明确约束（>=2）”即强制复杂
        if len(multi_task_hits) >= self.complexity_cfg.min_multi_task and \
           len(constraint_hits) >= self.complexity_cfg.min_constraints:
            score = 1.0
            reasons.append("force_complex: multi_task + constraints")
        
        # 只要包含代码/配置/Schema 且要求“优化/重构/排错/设计”即复杂
        if struct_hits and any(kw in text for kw in ["优化", "重构", "排错", "设计"]):
            score = 1.0
            reasons.append("force_complex: code + optimization")
        
        # 纯闲聊/简单问答（<=1 个目标 + 无约束）强制非复杂
        if not multi_task_hits and not constraint_hits and char_len < 50:
            score = 0.0
            reasons.append("force_simple: chat + no constraints")
        
        is_complex = score >= self.complexity_cfg.threshold_complex
        return is_complex, score, reasons
    
    def _generate_rag_query(self, raw_query: str) -> str:
        """
        生成检索友好的查询
        
        Args:
            raw_query: 原始查询
            
        Returns:
            检索友好的查询
        """
        # 移除礼貌用语
        polite_phrases = ["请", "麻烦", "谢谢", "您好", "请问"]
        rag_query = raw_query
        for phrase in polite_phrases:
            rag_query = rag_query.replace(phrase, "")
        
        # 保留实体和约束
        return rag_query.strip()
    
    def _calculate_fingerprint(self, text: str) -> str:
        """
        计算查询指纹
        
        Args:
            text: 输入文本
            
        Returns:
            指纹哈希
        """
        import hashlib
        return hashlib.md5(text.encode()).hexdigest()
    
    def _apply_to_messages(self, request: Dict[str, Any], user_text: str) -> bool:
        """
        应用增强到 messages 格式
        
        Args:
            request: AI 请求对象
            user_text: 用户输入文本
            
        Returns:
            是否成功应用
        """
        msgs = request.get("messages")
        if not isinstance(msgs, list):
            return False
        
        # 插入增强 system 消息
        system_msg = {"role": "system", "content": self.reread_cfg.system_template}
        request["messages"] = [system_msg] + msgs
        
        # 更新增强类型
        context = request.setdefault("context", {})
        context[self.reread_cfg.enhance_type_key] = "messages_system"
        
        return True
    
    def _apply_to_prompt(self, request: Dict[str, Any], user_text: str) -> bool:
        """
        应用增强到 prompt 格式
        
        Args:
            request: AI 请求对象
            user_text: 用户输入文本
            
        Returns:
            是否成功应用
        """
        # 包装 prompt
        wrapped_prompt = self.reread_cfg.prompt_template.format(
            raw_input=user_text[:self.reread_cfg.max_echo_chars]
        )
        
        # 存储原始 prompt
        context = request.setdefault("context", {})
        context[self.reread_cfg.raw_query_key] = user_text
        
        # 更新 prompt
        request["prompt"] = wrapped_prompt
        
        # 更新增强类型
        context[self.reread_cfg.enhance_type_key] = "prompt_wrap"
        
        return True
    
    def before(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """
        请求前处理：重写 Prompt
        
        Args:
            request: AI 请求对象
            
        Returns:
            修改后的请求
        """
        # 检查是否已应用增强
        context = request.setdefault("context", {})
        if context.get(self.reread_cfg.enhanced_key):
            logger.debug("ReReadingAdvisor: 已应用增强，跳过")
            return request
        
        # 提取用户输入
        user_text = self._extract_user_text(request)
        if not user_text:
            logger.debug("ReReadingAdvisor: 无用户输入，跳过")
            return request
        
        # 计算复杂度
        is_complex, score, reasons = self._calculate_complexity(user_text)
        
        # 存储复杂度信息
        context[self.reread_cfg.detector_reasons_key] = {
            "is_complex": is_complex,
            "score": score,
            "reasons": reasons
        }
        
        # 只对复杂问题应用增强
        if not is_complex:
            logger.debug(f"ReReadingAdvisor: 非复杂问题 (score={score:.2f})，跳过")
            return request
        
        # 应用增强
        if self.reread_cfg.prefer_messages and "messages" in request:
            success = self._apply_to_messages(request, user_text)
        else:
            success = self._apply_to_prompt(request, user_text)
        
        if success:
            # 存储原始查询和 RAG 查询
            context[self.reread_cfg.raw_query_key] = user_text
            context[self.reread_cfg.rag_query_key] = self._generate_rag_query(user_text)
            context[self.reread_cfg.query_fingerprint_key] = self._calculate_fingerprint(user_text)
            
            # 标记已应用增强
            context[self.reread_cfg.enhanced_key] = True
            context[self.reread_cfg.enhanced_query_key] = request.get("prompt", "") or ""
            
            logger.info(f"ReReadingAdvisor: 已应用增强 (score={score:.2f}, reasons={reasons[:3]}...)")
        else:
            logger.warning("ReReadingAdvisor: 增强应用失败")
        
        return request
    
    def advise_call(self, request: Dict[str, Any], chain) -> Dict[str, Any]:
        """
        同步调用增强
        
        Args:
            request: AI 请求
            chain: 调用链
            
        Returns:
            AI 响应
        """
        request = self.before(request)
        return chain.next_call(request)
    
    async def advise_stream(self, request: Dict[str, Any], chain):
        """
        流式调用增强
        
        Args:
            request: AI 请求
            chain: 调用链
            
        Yields:
            AI 响应流
        """
        request = self.before(request)
        async for response in chain.next_stream(request):
            yield response