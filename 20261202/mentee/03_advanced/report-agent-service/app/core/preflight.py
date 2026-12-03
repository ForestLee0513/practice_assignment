"""B-02: /health는 설정 및 GPU/DB 준비 확인이며 유료 모델 호출이 아니다."""
from app.services.errors import ServiceError

def require_cuda():
    import torch

    if torch.cuda.is_available():
        return 'cuda:0'
    if getattr(getattr(torch.backends, 'mps', None), 'is_available', lambda: False)():
        return 'mps'

    raise ServiceError('GPU_UNAVAILABLE')


def device_matches(actual, expected):
    actual = str(actual)
    # PyTorch/SentenceTransformers may expose Apple Silicon as either `mps`
    # or `mps:0`; both refer to the single MPS device.
    if expected == 'mps':
        return actual == 'mps' or actual.startswith('mps:')
    return actual == expected


def preflight(settings, repo):

    state = repo.preflight()
    gpu = require_cuda()
    if not state['eligible_vectors']:
        raise ServiceError('EMBEDDING_UNAVAILABLE','no_eligible_vectors')
    if not settings.llm_configured:
        raise ServiceError('LLM_UNAVAILABLE','not_configured')
    return {**state,'gpu':gpu,'embedding_model':settings.embedding_model,
            'reranker_model':settings.reranker_model,'llm':'configured','llm_live_verified':False}
