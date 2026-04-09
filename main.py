from pipeline import FeaturePipeline
import pandas as pd
import json


def main():

    # ======================
    # CONFIGURATION
    # ======================
    API_URL = "http://host.docker.internal:8000/api/v1/metrics/retrieval"

    payload = {
        # Example payload structure (adjust as needed)
        "application_id": 1,
        "blackbox_probe_name": "blackbox-app",
        "container_name": "backend",
        "lookback_window": "5m",
        "selection_mode": "manual",
        "manual_start": "2026-03-26T10:00:00",
        "manual_end": "2026-03-26T11:00:00"
    }

    # ======================
    # RUN PIPELINE
    # ======================
    pipeline = FeaturePipeline(API_URL)
    result_df = pipeline.run(payload)

    # ======================
    # OUTPUT
    # ======================
    if result_df is not None:
        print("\nFinal Feature Table:")
        print(result_df.head())

        # Save output
        json_output = result_df.reset_index().to_json(
            "final_features.json",
            orient="records",
            date_format="iso"
        )

        print("\nSaved to final_features.json ✅")

    else:
        print("Pipeline failed ❌")


if __name__ == "__main__":
    main()