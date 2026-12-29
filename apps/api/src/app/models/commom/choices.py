from django.db import models


class UserRole(models.TextChoices):
    ADMIN = "admin", "Admin"
    PERFUMER = "perfumer", "Perfumer"
    TESTER = "tester", "Tester"


class SkinType(models.TextChoices):
    OILY = "only", "Oleosa"
    DRY = "dry", "Seca"
    MIXED = "mixed", "Mista"
    NORMAL = "normal", "Normal"


class OlfactorySensitivity(models.TextChoices):
    HIGH = "high", "Alta"
    MEDIUM = "medium", "Média"
    LOW = "low", "Baixa"


class AdminDepartment(models.TextChoices):
    SUPPLY = "supply", "Suprimentos"
    QUALITY = "quality", "Qualidade"


class FormatFilesSupplier(models.TextChoices):
    JSON = "json", "JSON"
    CSV = "csv", "CSV"
    XML = "xml", "XML"


class OriginMaterial(models.TextChoices):
    NATURAL = "natural", "Natural"
    SYNTHETIC = "synthetic", "Sintético"
    BIOTECH = "biotech", "Biotecnológico"


class ExtractionMethodMaterial(models.TextChoices):
    STEAM_DISTILLATION = "steam_distillation", "Destilação a Vapor"
    COLD_PRESS = "cold_press", "Prensagem a Frio"
    SOLVENT = "solvent", "Solvente"
    SUPERCRITICAL_CO2 = "supercritical_co2", "CO2 Supercrítico"
    SYNTHESIS = "synthesis", "Síntese"


class PhysicalStateMaterial(models.TextChoices):
    SOLID = "solid", "Sólido"
    LIQUID = "liquid", "Líquido"
    GAS = "gas", "Gasoso"


class PyramidPosition(models.TextChoices):
    TOP = "top", "Topo"
    HEART = "heart", "Coração"
    BASE = "base", "Fundo"


class OlfactoryFamily(models.TextChoices):
    CITRUS = "citric", "Cítrico"
    WOODY = "woody", "Amadeirado"
    FLORAL = "floral", "Floral"
    ORIENTAL = "oriental", "Oriental"
    AROMATIC = "aromatic", "Aromático"
    GOURMAND = "gourmand", "Gourmand"
    ALDEHYDIC = "aldehydic", "Aldeídico"


class FragranceConcentration(models.TextChoices):
    PARFUM = "parfum", "Parfum"
    EDP = "edp", "EDP"
    EDT = "edt", "EDT"
    COLONIA = "colonia", "Colônia"


class Status(models.TextChoices):
    DRAFT = "draft", "Rascunho"
    IN_TESTING = "in_testing", "Em Teste"
    APPROVED = "approved", "Aprovado"
    ARCHIVED = "archived", "Arquivado"


class AttributeIngredient(models.TextChoices):
    ACTIVE_SCENT = "active_scent", "Ativo Olfativo"
    BASE_SOLVENT = "base_solvent", "Solvente Base"
    FIXATIVE = "fixative", "Fixador"


class ReasonsSample(models.TextChoices):
    IRRITATION_ALERT = "irritation_alert", "Alerta de Irritação"
    MANUAL = "manual", "Fórmula fechada manualmente"
    FORMULA_ARCHIVED = "formula_archived", "Fórmula Arquivada"
    PRODUCT_APPROVE = "product_approve", "Produto Aprovado"
    EXPIRED = "expired", "Prazo expirado"
    COMPLETED = "completed", "Avaliação concluída"
    APPROVED = "approved", "Fórmula aprovada"
    REJECTED = "rejected", "Amostra descartada / reprovada"
    CANCELLED = "cancelled", "Cancelada manualmente"
    INSUFFICIENT_VOLUME = "insufficient_volume", "Volume insuficiente"


class TimeElapsedHours(models.IntegerChoices):
    ONE_HOUR = 1, "1 hora"
    FOUR_HOURS = 4, "4 horas"
    EIGHT_HOURS = 8, "8 horas"
    TWENTY_FOUR_HOURS = 24, "24 horas"


class SkinReaction(models.TextChoices):
    NONE = "none", "Padrão"
    MILD_REDNESS = "mild_redness", "Vermelhidão Leve"
    IRRITATION = "irritation", "Irritação"


class VolumeML(models.IntegerChoices):
    ML_30 = 30, "30 ml"
    ML_50 = 50, "50 ml"
    ML_100 = 100, "100 ml"
    ML_200 = 200, "200 ml"


class Audience(models.TextChoices):
    MASCULINE = "masculine", "Masculino"
    FEMININE = "feminine", "Feminino"
    UNISEX = "unisex", "Unissex"


class ProductStatus(models.TextChoices):
    PRE_PRODUCTION = "pre_production", "Pré-produção"
    CATALOG_ACTIVE = "catalog_active", "Catálogo Ativo"
    DISCONTINUED = "discontinued", "Descontinuado"
