import pandas as pd
import numpy as np


def sample_csv_chunks(input_file, output_file, n, total_rows, chunk_size=100_000, seed=42):

    #Pick 2,000,000 indicies out of 20,000,000 randomly
    rng = np.random.default_rng(seed)
    target_indices = np.sort(rng.choice(total_rows, size=n, replace=False))

    print(target_indices)

    selected_chunks = []
    total_rows_sampled = 0

    for chunk in pd.read_csv(input_file, chunksize=chunk_size):
        start_current_chunk_index, end_current_chunk_index = total_rows_sampled, total_rows_sampled + len(chunk)

        # Create a bool array to tell which of the random indices fall inside the current chunk’s range
        mask = (target_indices >= start_current_chunk_index) & (target_indices < end_current_chunk_index)
       
       #Get indicies from the 2,000,000 in this chunk as local indicies 
        if mask.any():
            local_rows_indicies = target_indices[mask] - start_current_chunk_index
            selected_chunks.append(chunk.iloc[local_rows_indicies])

        total_rows_sampled += len(chunk)
        if total_rows_sampled >= total_rows or len(np.concatenate(selected_chunks)) >= n:
            break

    sampled_dataset = pd.concat(selected_chunks, ignore_index=True)
    sampled_dataset.to_csv(output_file, index=False)


if __name__ == "__main__":
    input_file = "D:/Fall 2025/Fund ML/Project/.venv/source/datasets/unsampled_dataset.csv"
    output_file = "sampled_dataset.csv"
    n = 2_000_000
    total_rows = 20_000_000 

    sample_csv_chunks(input_file, output_file, n, total_rows)