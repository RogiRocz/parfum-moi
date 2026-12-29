from datetime import datetime

from factory.declarations import LazyFunction, Maybe, SubFactory
from factory.django import DjangoModelFactory
from factory.faker import Faker
from factory.fuzzy import FuzzyChoice

from app.models.commom.choices import ReasonsSample, SkinReaction, TimeElapsedHours
from app.models.factories.formula_factory import FormulaFactory
from app.models.factories.user_factory import TesterUserFactory
from app.models.sample import Sample, SensoryEvaluation

PERCEIVED_NOTES = [
    "Bright citrus opening with a crisp bergamot top note, drying down to a soft powdery musk.",
    "Rich woody heart with subtle smoky undertones; slightly sharp in the first 10 minutes.",
    "Sweet vanilla and amber drydown, very warm and comforting with moderate projection.",
    "Fresh aquatic accord balanced with crushed green leaves and a clean floral finish.",
    "Heavy floral bouquet dominated by jasmine and tuberose; feels slightly overpowering on skin.",
    "Spicy peppercorn and cardamom kick at the start, fading smoothly into earthy vetiver.",
    "Clean soapy trail with hints of white tea and delicate neroli; great longevity.",
    "Deep resinous base with leather and oud nuances; lingers strongly after 8 hours.",
    "Juicy berry and pear opening that turns pleasantly creamy with sandalwood in the base.",
    "Mild herbaceous scent with lavender and rosemary; fades quickly and sits close to the skin.",
]


class SampleFactory(DjangoModelFactory):
    class Meta:
        model = Sample

    blind_code = Faker("bothify", text="CODE - ?#?#?#?")
    formula = SubFactory(FormulaFactory)
    batch_volume_ml = Faker("random_element", elements=(30, 50, 100, 200))
    is_testing = Faker("boolean", chance_of_getting_true=100)
    closed_reason = Maybe(
        decider=is_testing,
        yes_declaration=FuzzyChoice(ReasonsSample.values),  # type: ignore[arg-type]
        no_declaration="",  # type: ignore[arg-type]
    )
    closed_at = Maybe(
        decider=is_testing,
        yes_declaration=LazyFunction(datetime.now),  # type: ignore[arg-type]
        no_declaration=None,  # type: ignore[arg-type]
    )
    last_evaluation = Faker("past_datetime")


class SensoryEvaluationFactory(DjangoModelFactory):
    class Meta:
        model = SensoryEvaluation

    sample = SubFactory(SampleFactory)
    tester = SubFactory(TesterUserFactory)
    time_elapsed_hours = FuzzyChoice(TimeElapsedHours.values)
    perceived_notes = Faker("random_element", elements=PERCEIVED_NOTES)
    projection_score = Faker("random_element", elements=range(1, 6))
    skin_reaction = FuzzyChoice(SkinReaction.values)
    comments = LazyFunction(
        lambda: (
            Faker("sentence", nb_words=6)
            if Faker("boolean", chance_of_getting_true=30)
            else ""
        )
    )
