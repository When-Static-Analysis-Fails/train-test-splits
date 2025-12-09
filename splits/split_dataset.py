import os
import pandas as pd
from sklearn.feature_selection import VarianceThreshold
from splits.best_time_split.best_split import print_statistics
from splits.best_time_split.config import config
from splits.best_time_split.malware_dataset import MalwareDataset
import os
import sklearn.model_selection as ms
import logging
import pickle

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)


def train_test_split(filter_dupl: bool = False):
    malware_dataset = MalwareDataset(filter_dupl=filter_dupl)

    # Load the dataset
    dataset_env_name = "RAW_DATASET_PATH"
    if dataset_env_name in os.environ:
        dataset_path = os.getenv(dataset_env_name)
        with open(dataset_path, "rb") as f:
            X = pickle.load(f)
        X.columns = [str(col) for col in X.columns]

        cols_to_encode = [
            "pesectionProcessed_entrypointSection_name",
            "header_coff_machine",
            "header_optional_subsystem",
            "general_is_pe",
        ] + [f"general_start_byte_{i}" for i in range(4)]
        for col_to_encode in cols_to_encode:
            if col_to_encode in X.columns:
                # One-hot encode only that column
                X = pd.get_dummies(X, columns=[col_to_encode], prefix=col_to_encode)

        y = X["family"]
        X.drop(columns=["family"], inplace=True)
        X = X.loc[malware_dataset.df_malware_family_fsd["sha256"]]
        y = y.loc[malware_dataset.df_malware_family_fsd["sha256"]]

        # Perform time-based split
        X_proper_train, X_cal = (
            X.loc[malware_dataset.proper_training_dataset["sha256"]],
            X.loc[malware_dataset.calibration_dataset["sha256"]],
        )
        X_train, X_test = (
            X.loc[malware_dataset.training_dataset["sha256"]],
            X.loc[malware_dataset.testing_dataset["sha256"]],
        )

        # Remove features with zero variance
        sel = VarianceThreshold()
        sel.fit(X_train)
        selected_columns = X_train.columns[sel.get_support()]
        X_train = X_train[selected_columns]
        X_test = X_test[selected_columns]

        X_proper_train = X_proper_train[selected_columns]
        X_cal = X_cal[selected_columns]

    else:
        X = malware_dataset.df_malware_family_fsd.copy()
        X.set_index("sha256", inplace=True)
        y = X["family"]
        X.drop(columns=["family"], inplace=True)
        # Perform time-based split
        X_train, X_test = (
            X.loc[malware_dataset.training_dataset["sha256"]],
            X.loc[malware_dataset.testing_dataset["sha256"]],
        )
        X_proper_train, X_cal = (
            X.loc[malware_dataset.proper_training_dataset["sha256"]],
            X.loc[malware_dataset.calibration_dataset["sha256"]],
        )

    y_proper_train, y_cal = (
        y.loc[malware_dataset.proper_training_dataset["sha256"]],
        y.loc[malware_dataset.calibration_dataset["sha256"]],
    )
    y_train, y_test = (
        y.loc[malware_dataset.training_dataset["sha256"]],
        y.loc[malware_dataset.testing_dataset["sha256"]],
    )
    test_p = len(y_test) / (len(y_train) + len(y_test))
    cal_p = len(y_cal) / (len(y_proper_train) + len(y_cal))

    dupl_dataset_type = "nondupl" if filter_dupl else "dupl"
    output_path = os.path.join(
        config.final_dataset_directory,
        config.dataset_name,
        dupl_dataset_type,
        "time_split",
    )
    os.makedirs(output_path, exist_ok=True)

    logging.info("Saving time-based train/test split...")

    def save_all_data():
        save_data(os.path.join(output_path, "X_proper_train.pkl"), X_proper_train)
        save_data(os.path.join(output_path, "X_cal.pkl"), X_cal)
        save_data(os.path.join(output_path, "y_proper_train.pkl"), y_proper_train)
        save_data(os.path.join(output_path, "y_cal.pkl"), y_cal)
        save_data(os.path.join(output_path, "X_train.pkl"), X_train)
        save_data(os.path.join(output_path, "X_test.pkl"), X_test)
        save_data(os.path.join(output_path, "y_train.pkl"), y_train)
        save_data(os.path.join(output_path, "y_test.pkl"), y_test)

    save_all_data()
    logging.info("Done")

    # Perform random split
    rnd_seed = 42
    X_train, X_test, y_train, y_test = ms.train_test_split(
        X, y, test_size=test_p, random_state=rnd_seed
    )
    X_proper_train, X_cal, y_proper_train, y_cal = ms.train_test_split(
        X_train, y_train, test_size=cal_p, random_state=rnd_seed
    )

    output_path = os.path.join(
        config.final_dataset_directory,
        config.dataset_name,
        dupl_dataset_type,
        "random_split",
    )
    os.makedirs(output_path, exist_ok=True)

    logging.info("Computing train/test random split...")
    print_statistics(y_train, y_test)
    logging.info("Computing proper train/calibration random split...")
    print_statistics(y_proper_train, y_cal)
    logging.info("Saving random train/test split...")
    save_all_data()
    logging.info("Done")


def save_data(data_path: str, obj: object):
    with open(data_path, "wb") as f:
        pickle.dump(obj, f)


if __name__ == "__main__":
    train_test_split(filter_dupl=False)
