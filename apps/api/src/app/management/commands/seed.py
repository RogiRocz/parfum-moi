import random
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction
from factory.faker import Faker

from app.models.commom.choices import TimeElapsedHours
from app.models.factories.formula_factory import (
    FormulaFactory,
    FormulaIngredientFactory,
)
from app.models.factories.product_factory import ProductFactory
from app.models.factories.raw_material_factory import RawMaterialFactory
from app.models.factories.sample_factory import (
    SampleFactory,
    SensoryEvaluationFactory,
)
from app.models.factories.supplier_factory import SupplierFactory
from app.models.factories.user_factory import (
    AdminUserFactory,
    PerfumerUserFactory,
    TesterUserFactory,
)
from app.models.formula import Formula, FormulaIngredient
from app.models.product import Product
from app.models.profiles import AdminProfile, PerfumerProfile, TesterProfile
from app.models.raw_material import RawMaterial
from app.models.sample import Sample, SensoryEvaluation
from app.models.supplier import Supplier
from app.models.user import BaseUser


def _normalized_percentages(count: int) -> list[Decimal]:
    weights = [random.uniform(1, 10) for _ in range(count)]
    total = sum(weights)
    percentages = [round(Decimal(str(w / total * 100)), 2) for w in weights]
    percentages[-1] += Decimal("100.00") - sum(percentages)
    return percentages


class Command(BaseCommand):
    help = "Popula o banco de dados utilizando as factories do projeto."

    def add_arguments(self, parser):
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Remove os dados existentes (exceto superusuários) antes de popular.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options["clear"]:
            self.stdout.write("Limpando dados anteriores...")
            SensoryEvaluation.objects.all().delete()
            Sample.objects.all().delete()
            Product.objects.all().delete()
            FormulaIngredient.objects.all().delete()
            Formula.objects.all().delete()
            RawMaterial.objects.all().delete()
            Supplier.objects.all().delete()
            TesterProfile.objects.all().delete()
            PerfumerProfile.objects.all().delete()
            AdminProfile.objects.all().delete()
            BaseUser.objects.filter(is_superuser=False).delete()

        with Faker.override_default_locale("pt_BR"):
            # 1. Perfis (cada factory já cria seu BaseUser via SubFactory)
            admins = AdminUserFactory.create_batch(3)
            perfumers = PerfumerUserFactory.create_batch(5)
            testers = TesterUserFactory.create_batch(10)

            # 2. Fornecedores e Matérias-primas
            suppliers = SupplierFactory.create_batch(6)
            raw_materials = [
                RawMaterialFactory(supplier=random.choice(suppliers)) for _ in range(25)
            ]

            # 3. Fórmulas (1 por perfumista — OneToOneField) e Ingredientes (soma = 100.00%)
            formulas = []
            for perfumer in perfumers:
                chosen_materials = random.sample(
                    raw_materials, k=min(random.randint(3, 6), len(raw_materials))
                )
                formula = FormulaFactory(
                    creator=perfumer.user,
                    working_title=f"Working in {chosen_materials[0].name}",
                )
                formulas.append(formula)

                percentages = _normalized_percentages(len(chosen_materials))
                for rm, pct in zip(chosen_materials, percentages, strict=True):
                    FormulaIngredientFactory(
                        formula=formula,
                        raw_material=rm,
                        percentage=pct,
                    )

            # 4. Produtos (OneToOneField com Formula e AdminProfile)
            products = [
                ProductFactory(approved_formula=formula, approved_by=admin)
                for formula, admin in zip(formulas, admins)
            ]

            # 5. Amostras e Avaliações Sensoriais
            samples = []
            for formula in formulas:
                samples.extend(
                    SampleFactory.create_batch(
                        random.randint(1, 2),
                        formula=formula,
                    )
                )

            evaluations = []
            seen_keys: set[tuple[int, int, int]] = set()
            for sample in samples:
                chosen_testers = random.sample(testers, k=min(3, len(testers)))
                for tester in chosen_testers:
                    time_elapsed = random.choice(TimeElapsedHours.values)
                    key = (sample.pk, tester.pk, time_elapsed)
                    if key in seen_keys:
                        continue
                    seen_keys.add(key)

                    evaluations.append(
                        SensoryEvaluationFactory(
                            sample=sample,
                            tester=tester,
                            time_elapsed_hours=time_elapsed,
                        )
                    )

        self.stdout.write(
            self.style.SUCCESS(
                "Seed concluído com sucesso!\n"
                f"  Admins: {len(admins)} | Perfumistas: {len(perfumers)} | Testadores: {len(testers)}\n"
                f"  Fornecedores: {len(suppliers)} | Matérias-primas: {len(raw_materials)}\n"
                f"  Fórmulas: {len(formulas)} | Produtos: {len(products)}\n"
                f"  Amostras: {len(samples)} | Avaliações: {len(evaluations)}"
            )
        )
