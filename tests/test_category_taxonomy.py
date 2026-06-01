from paper_recommender.category_taxonomy import category_title


def test_category_title_returns_official_subject_name() -> None:
    assert category_title("cs.CL") == "Computation and Language"
    assert category_title("cs.LG") == "Machine Learning"


def test_category_title_returns_legacy_archive_name() -> None:
    assert category_title("acc-phys") == "Accelerator Physics"
    assert category_title("adap-org") == "Adaptation and Self-Organizing Systems"
    assert category_title("astro-ph") == "Astrophysics"
    assert category_title("q-alg") == "Quantum Algebra"


def test_category_title_falls_back_to_unknown_category_code() -> None:
    assert category_title("legacy.unknown") == "legacy.unknown"
