from fraud_detection.data import _synthetic


def test_synthetic_is_imbalanced():
    df = _synthetic(2000, 42)
    assert "Class" in df.columns
    assert df.shape[1] == 31  # 30 features + Class
    fraud_rate = df["Class"].mean()
    assert 0.0 < fraud_rate < 0.1  # rare positive class
