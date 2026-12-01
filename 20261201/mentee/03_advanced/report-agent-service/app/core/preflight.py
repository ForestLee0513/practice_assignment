"""B-02: /health는 설정 및 CUDA/DB 준비 확인이며 유료 모델 호출이 아니다."""
from app.services.errors import ServiceError

def require_cuda():
    import torch
    if torch.cuda.is_available():
        return 'cuda:0'
    if torch.backends.mps.is_available():
        return 'mps'

    raise ServiceError('GPU_UNAVAILABLE')


def preflight(settings, repo):

    state = repo.preflight()
    gpu = require_cuda()
    if not state['eligible_vectors']:
        raise ServiceError('EMBEDDING_UNAVAILABLE','no_eligible_vectors')
    if not settings.llm_configured:
        raise ServiceError('LLM_UNAVAILABLE','not_configured')
    return {**state,'gpu':gpu,'embedding_model':settings.embedding_model,
            'reranker_model':settings.reranker_model,'llm':'configured','llm_live_verified':False}
