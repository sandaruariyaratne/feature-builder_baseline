import pandas as pd

from data_ingestion import DataIngestor
from data_preprocessing import DataPreprocessor
from windowing import WindowingEngine
from aggregation import AggregationEngine
from transformation import TransformationLayer
from featureValidation import FeatureValidator


class FeaturePipeline:

    def __init__(self, api_url: str):
        self.ingestor = DataIngestor(api_url)
        self.preprocessor = DataPreprocessor()
        self.windower = WindowingEngine(window_size="15s")
        self.aggregator = AggregationEngine()
        self.transformer = TransformationLayer()
        self.validator = FeatureValidator()

    def run(self, payload: dict, return_windows: bool = False):

        # ======================
        # 1. INGESTION
        # ======================
        df = self.ingestor.ingest(payload)
        if df.empty:
            print("Pipeline stopped: ingestion returned empty DataFrame.")
            return None

        # ======================
        # 2. PREPROCESSING
        # ======================
        df = self.preprocessor.clean(df)
        if df.empty:
            print("Pipeline stopped: preprocessing returned empty DataFrame.")
            return None

        # ======================
        # 3. WINDOWING
        # ======================
        windows = self.windower.create_windows(df)
        if not windows:
            print("Pipeline stopped: no windows generated.")
            return None

        # ======================
        # 4. AGGREGATION
        # ======================
        features_df = self.aggregator.aggregate(windows)
        if features_df.empty:
            print("Pipeline stopped: aggregation returned empty DataFrame.")
            return None

        # ======================
        # 5. TRANSFORMATION
        # ======================
        transformed_df = self.transformer.transform(features_df)
        if transformed_df.empty:
            print("Pipeline stopped: transformation returned empty DataFrame.")
            return None

        # ======================
        # 6. VALIDATION
        # ======================
        is_valid = self.validator.validate(transformed_df)
        if not is_valid:
            print("Pipeline stopped: validation failed.")
            return None

        print("Pipeline execution completed successfully ✅")

        if return_windows:
            return transformed_df, windows

        return transformed_df