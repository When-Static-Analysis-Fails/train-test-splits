# Train/Test Splits

This project allows the user to perform a *time-based* and *random-based* train/test splits for a malware dataset, and prepare it for *malware family classification*.

## Prerequisites
- *Setup* the PE malware directory and VT reports directory such that they have the following structure:

    ```plaintext
    <YOUR_PE_MALWARE_DIR>/
    ├── <FAMILY_0>/
    │   ├── SHA_0_0
    │   ├── SHA_0_1
    │   ├── ...
    │   └──
    ├── <FAMILY_1>/
    │   ├── SHA_1_0
    │   ├── ...
    │   └──
    ├── ...
    └── 
    ```

    where `FAMILY_0,  FAMILY_1, ...` are the directories named with the malware family and `SHA_0_0,  SHA_0_1, ...` are the PE files named with their SHA256.

    ```plaintext
    <YOUR_VTREPORTS_DIR>/
    ├── <FAMILY_0>/
    │   ├── SHA_0_0
    │   ├── SHA_0_1
    │   ├── ...
    │   └──
    ├── <FAMILY_1>/
    │   ├── SHA_1_0
    │   ├── ...
    │   └──
    ├── ...
    └── 
    ```
    where `SHA_0_0,  SHA_0_1, ...` are the VT reports named with the SHA256 or the respective sample.

- *Prepare* the vectorized dataset by making sure it is a pandas DataFrame with `sha256` as the index and that it contains `family` column. Save the dataframe using pickle (Python version in the Dockerfile)
- *Make sure* to have a running and active version of [Docker](https://docs.docker.com/engine/install/).


## Usage

- *Setup* the env variables and *Run* Docker:
    ```bash

    PE_DATASET_NAME=<YOUR_PE_DATASET_NAME>
    PE_DATASET_DIR=<YOUR_PE_DATASET_PATH>
    VTREPORTS_DIR=<YOUR_VTREPORTS_PATH>

    VECT_DATASET_DIR=<YOUR_VECTORIZED_DATASET_DIR>
    VECT_DATASET_NAME=<YOUR_VECTORIZED_DATASET_FILENAME> # vectorized dataset in pickle format 

    SPLITTED_DATASET_DIR=<YOUR_SPLITTED_DATASET_DIR> #e.g. "$(pwd)/splitted_dataset/"

    ENV_VARS=(
    -e BASE_OUTPUT_PATH="/usr/app/splitted_dataset/"
    -e PE_DATASET_NAME="$PE_DATASET_NAME"
    -e MALWARE_DIR_PATH="/usr/app/malware_dir/"
    -e VTREPORTS_PATH="/usr/app/vt_reports/"
    )
    ENV_VARS+=(-e RAW_DATASET_PATH="/usr/app/raw_dataset/$VECT_DATASET_NAME")

    docker run \
    --name train-test-split-$PE_DATASET_NAME-post \
    "${ENV_VARS[@]}" \
    -v $SPLITTED_DATASET_DIR/post/:/usr/app/splitted_dataset/ \
    -v $VECT_DATASET_DIR:/usr/app/raw_dataset/ \
    -v $PE_DATASET_DIR:/usr/app/malware_dir/ \
    -v $VTREPORTS_DIR:/usr/app/vt_reports/ \
    train-test-splits
    ```
