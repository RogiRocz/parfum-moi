from __future__ import annotations

from enum import StrEnum


class ErrorCode(StrEnum):
    # Genéricos / Sistema
    INTERNAL_SERVER_ERROR = "internal_server_error"
    BAD_REQUEST = "bad_request"
    VALIDATION_ERROR = "validation_error"
    NOT_FOUND = "not_found"
    METHOD_NOT_ALLOWED = "method_not_allowed"
    CONFLICT = "conflict"
    UNPROCESSABLE_ENTITY = "unprocessable_entity"
    TOO_MANY_REQUESTS = "too_many_requests"

    # Autenticação e Autorização
    AUTHENTICATION_FAILED = "authentication_failed"
    NOT_AUTHENTICATED = "not_authenticated"
    TOKEN_EXPIRED = "token_expired"
    TOKEN_INVALID = "token_invalid"
    PERMISSION_DENIED = "permission_denied"
    ACCOUNT_INACTIVE = "account_inactive"

    # Regras de Negócio / Domínio
    RESOURCE_ALREADY_EXISTS = "resource_already_exists"
    INVALID_STATE_TRANSITION = "invalid_state_transition"
    BUSINESS_RULE_VIOLATION = "business_rule_violation"
    EXTERNAL_SERVICE_UNAVAILABLE = "external_service_unavailable"
    FORMULA_LOCKED = "formula_locked"
    PERCENTAGE_SUM_EXCEEDED = "percentage_sum_exceeded"
    INCOMPLETE_FORMULA_PERCENTAGE = "incomplete_formula_percentage"
    CONCENTRATION_MISMATCH = "concentration_mismatch"
    FORMULA_CANNOT_BE_SAMPLE = "formula_cannot_be_sample"
    IRRITATION_ALERT = "irritation_alert"
    DUPLICATE_TIME_EVALUATION = "duplicate_time_evaluation"
    APPROVAL_CRITERIA_NOT_MET = "approval_criteria_not_met"
    FORMULA_ALREADY_PROMOTED = "formula_already_promoted"


class ErrorMessage(StrEnum):
    INTERNAL_SERVER_ERROR = "Ocorreu um erro interno inesperado no servidor."
    BAD_REQUEST = "A requisição enviada é inválida."
    VALIDATION_ERROR = "Um ou mais campos falharam na validação."
    NOT_FOUND = "O recurso solicitado não foi encontrado."
    METHOD_NOT_ALLOWED = "Método HTTP não permitido para este endpoint."
    CONFLICT = "Conflito com o estado atual do recurso."
    UNPROCESSABLE_ENTITY = "Não foi possível processar a entidade informada."
    TOO_MANY_REQUESTS = (
        "Muitas requisições em um curto período. Tente novamente mais tarde."
    )

    AUTHENTICATION_FAILED = "Credenciais inválidas."
    NOT_AUTHENTICATED = "Autenticação necessária para acessar este recurso."
    TOKEN_EXPIRED = "O token de acesso expirou."
    TOKEN_INVALID = "O token de acesso é inválido."
    PERMISSION_DENIED = "Você não tem permissão para executar esta ação."
    ACCOUNT_INACTIVE = "Esta conta de usuário está desativada."

    RESOURCE_ALREADY_EXISTS = "Já existe um registro com os dados informados."
    INVALID_STATE_TRANSITION = "A transição de estado solicitada não é permitida."
    BUSINESS_RULE_VIOLATION = "A operação viola uma regra de negócio."
    EXTERNAL_SERVICE_UNAVAILABLE = (
        "Um serviço externo está temporariamente indisponível."
    )
    FORMULA_LOCKED = (
        "Fórmulas em teste, aprovadas ou arquivadas são somente leitura. "
        "Crie uma nova versão para fazer ajustes."
    )
    PERCENTAGE_SUM_EXCEEDED = "A soma das porcentagens ultrapassa o limite permitido."
    INCOMPLETE_FORMULA_PERCENTAGE = (
        "A soma das porcentagens está incompleta e não atinge o total necessário."
    )
    CONCENTRATION_MISMATCH = "A concentração informada não corresponde ao esperado."
    FORMULA_CANNOT_BE_SAMPLE = "A fórmula não pode se tornar uma amostra pois seu status não é rascunho ou em testagem."
    IRRITATION_ALERT = "Amostra com múltiplas avaliações de irritação na pele."
    DUPLICATE_TIME_EVALUATION = (
        "Já existe uma avaliação registrada para este mesmo horário."
    )
    APPROVAL_CRITERIA_NOT_MET = "Os critérios de aprovação não foram atendidos."
    FORMULA_ALREADY_PROMOTED = "Esta fórmula já foi promovida anteriormente."
