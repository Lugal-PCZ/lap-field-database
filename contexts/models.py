from django.db import models
from django.db.models import F
from django.db.models.functions import Lower
from django.core.files.storage import FileSystemStorage
from django.core.validators import MinValueValidator
from django.utils import timezone

from django_advance_thumbnail import AdvanceThumbnailField

from accounts.models import CustomUser
from lapinfo.models import Area, Season


class Locale(models.Model):
    METHOD_CHOICES = [
        ("Excavation", "Excavation"),
        ("Scraping", "Scraping"),
        ("Survey", "Survey"),
        ("Surface Find", "Surface Find"),
    ]
    name = models.CharField(
        max_length=100,
        null=False,
    )
    area = models.ForeignKey(
        Area,
        on_delete=models.PROTECT,
        related_name="locales",
        null=False,
    )
    method = models.CharField(
        max_length=20,
        choices=METHOD_CHOICES,
        null=False,
    )
    geometry = models.JSONField(
        null=True,
        blank=True,
        verbose_name="Geometry (GeoJSON)",
    )
    notes = models.TextField(
        null=True,
        blank=True,
    )

    class Meta:
        db_table = "lap_locales"
        constraints = [
            models.UniqueConstraint(
                Lower("name"),
                name="unique_locale_name",
                violation_error_message="This name already exists.",
            ),
        ]
        ordering = [
            "name",
        ]

    def __str__(self):
        return self.name

    def formatted_name(self):
        if self.name.startswith("Trench"):
            return f"{self.area.shortname}_{self.name}"  # type: ignore
        else:
            return self.name


class SUPrefix(models.Model):
    prefix = models.CharField(
        max_length=2,
        null=False,
    )
    feature = models.CharField(
        max_length=20,
        null=False,
    )

    class Meta:
        db_table = "lap_suprefixes"
        verbose_name_plural = "SU Prefixes"
        ordering = ["prefix"]
        constraints = [
            models.UniqueConstraint(
                Lower("prefix"),
                name="unique_prefix_prefix",
                violation_error_message="This prefix already exists.",
            ),
            models.UniqueConstraint(
                Lower("feature"),
                name="unique_prefix_feature",
                violation_error_message="This feature already exists.",
            ),
        ]

    def __str__(self):
        return self.feature

    def formatted_name(self):
        return f"{self.prefix} ({self.feature})"


class SU(models.Model):
    number = models.IntegerField(
        null=True,
        verbose_name="SU Number",
        validators=[MinValueValidator(0)],
    )
    locus = models.CharField(
        max_length=10,
        null=True,
        blank=True,
        verbose_name="1LAP/3LAP Locus",
    )
    locale = models.ForeignKey(
        Locale,
        on_delete=models.PROTECT,
        related_name="sus",
        null=False,
    )
    seasons = models.ManyToManyField(
        Season,
        default=Season.objects.last().pk,  # type: ignore
    )
    dateassigned = models.DateField(
        null=False,
        default=timezone.now,
        verbose_name="Date Assigned",
    )
    recordedby = models.ForeignKey(
        CustomUser,
        null=False,
        on_delete=models.PROTECT,
        verbose_name="Recorded By",
    )
    elevationtop = models.CharField(
        max_length=50,
        null=True,
        blank=True,
        verbose_name="Elevation (top)",
    )
    elevationbottom = models.CharField(
        max_length=50,
        null=True,
        blank=True,
        verbose_name="Elevation (bottom)",
    )
    color = models.CharField(
        max_length=50,
        null=True,
        blank=True,
    )
    composition = models.CharField(
        max_length=50,
        null=True,
        blank=True,
    )
    texture = models.CharField(
        max_length=50,
        null=True,
        blank=True,
    )
    inclusions = models.CharField(
        max_length=50,
        null=True,
        blank=True,
    )
    dimensions = models.CharField(
        max_length=50,
        null=True,
        blank=True,
    )
    sameas = models.CharField(
        max_length=50,
        null=True,
        blank=True,
        verbose_name="Same As",
    )
    coveredby = models.CharField(
        max_length=50,
        null=True,
        blank=True,
        verbose_name="Covered By",
    )
    covers = models.CharField(
        max_length=50,
        null=True,
        blank=True,
    )
    cutby = models.CharField(
        max_length=50,
        null=True,
        blank=True,
        verbose_name="Cut By",
    )
    abuts = models.CharField(
        max_length=50,
        null=True,
        blank=True,
    )
    cuts = models.CharField(
        max_length=50,
        null=True,
        blank=True,
    )
    filledby = models.CharField(
        max_length=50,
        null=True,
        blank=True,
        verbose_name="Filled By",
    )
    fills = models.CharField(
        max_length=50,
        null=True,
        blank=True,
    )
    prefix = models.ForeignKey(
        SUPrefix,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="SUs",
        verbose_name="Feature Type",
    )
    description = models.TextField(
        null=True,
        blank=True,
    )
    interpretation = models.TextField(
        null=True,
        blank=True,
    )
    notes = models.TextField(
        null=True,
        blank=True,
    )
    architecturalfeatures = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        verbose_name="Architectural Features",
    )
    architecturaltechnique = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        verbose_name="Architectural Technique",
    )
    photogrammetrynumbers = models.CharField(
        max_length=200,
        null=True,
        blank=True,
        verbose_name="Photogrammetry Numbers",
    )
    photos = models.CharField(
        max_length=200,
        null=True,
        blank=True,
    )
    voided = models.BooleanField(
        null=False,
        default=False,
    )
    tracing = models.FileField(
        upload_to="uploads/sus/tracings/",
        null=True,
        blank=True,
    )
    tracing_onscreen = AdvanceThumbnailField(
        source_field="tracing",  # type: ignore
        upload_to="uploads/sus/tracings/onscreen/",
        size=(310, 310),  # type: ignore
        null=True,
        blank=True,
    )
    tracing_pdf = AdvanceThumbnailField(
        source_field="tracing",  # type: ignore
        upload_to="uploads/sus/tracings/pdf/",
        size=(600, 600),  # type: ignore
        null=True,
        blank=True,
    )
    worldfile = models.FileField(
        storage=FileSystemStorage(location="/tmp/"),
        max_length=200,
        null=True,
        blank=True,
        verbose_name="World File",
    )
    worldfile_contents = models.TextField(
        null=True,
        blank=True,
    )

    class Meta:
        db_table = "lap_sus"
        verbose_name_plural = "SUs"
        ordering = [
            F("number").asc(nulls_first=True),
            "locus",
            "locale",
        ]
        constraints = [
            models.UniqueConstraint(
                "number",
                name="unique_su_number",
                violation_error_message="This number already exists.",
            ),
            models.UniqueConstraint(
                Lower("locus"),
                name="unique_su_locus",
                violation_error_message="This locus already exists.",
            ),
        ]

    def __str__(self):
        if str(self.locus).startswith("Wall"):  # special case for a handful of contexts that were named "Wall n"
            return self.locus
        elif "LAPTT" in str(self.locale):  # special case for layer names in Reed’s sondages
            return f"Layer {self.locus}"
        elif self.locus:
            return f"Locus {self.locus}"
        elif self.prefix and self.number:
            return f"SU {self.prefix.prefix}.{self.number:05d}"
        elif self.number is None:
            return f"SU 0 ({self.locale})"
        else:
            return f"SU {self.number:05d}"

    def tracingexportname(
        self,
    ):  # formats names in a manner that's friendly for exports of tracing jpegs and worldfiles
        if str(self.locus).startswith("Wall"):  # special case for a handful of contexts that were named "Wall n"
            name = self.locus
        elif self.locus:
            name = f"Locus_{self.locus}"
        elif self.number is None:
            name = f"SU_0"
        else:
            name = f"SU_{self.number}"
        name = (
            name.replace(" ", "_")  # type: ignore
            .replace("/", "_")
            .replace(":", "_")
            .replace(chr(92), "_")
            .replace(".", "_")
            .replace("(", "")
            .replace(")", "")
        )
        return name

    def save(self, *args, **kwargs):
        if not self.tracing:
            self.worldfile = None
            self.worldfile_contents = None
        if self.worldfile:
            self.worldfile_contents = self.worldfile.read().decode("UTF-8")  # type: ignore
            self.worldfile = None
        super(SU, self).save(*args, **kwargs)
