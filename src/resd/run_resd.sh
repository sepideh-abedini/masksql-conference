set -euo pipefail

DATA=$(realpath "$1")
DEVICE=${2:-cpu}
MODEL=$(realpath .cache/resd/text2sql_schema_item_classifier)

cd "$(dirname "$0")"
export TORCH_DEVICE=$DEVICE

python preprocessing.py \
--mode "test" \
--table_path "$DATA/tables.json" \
--input_dataset_path "$DATA/questions.json" \
--output_dataset_path "$DATA/preprocessed_test.json" \
--db_path "$DATA/databases" \
--target_type "sql"

python schema_item_classifier.py \
--batch_size 32 \
--device 0 \
--seed 42 \
--save_path "$MODEL" \
--dev_filepath "$DATA/preprocessed_test.json" \
--output_filepath "$DATA/test_with_probs.json" \
--use_contents \
--add_fk_info \
--mode "test"

python text2sql_data_generator.py \
--input_dataset_path "$DATA/test_with_probs.json" \
--output_dataset_path "$DATA/resd_output_orig.json" \
--topk_table_num 4 \
--topk_column_num 5 \
--mode "test" \
--use_contents \
--add_fk_info \
--output_skeleton \
--target_type "sql"

python add_qid.py \
--src "$DATA/questions.json" \
--dst "$DATA/resd_output_orig.json" \
--out "$DATA/resd_output.json" \
--prop "idx"
