document.addEventListener("DOMContentLoaded", function () {
    const typeField = document.querySelector("#id_type");

    const fieldMap = {
        "entry": ["entry_threshold"],
        "streak": ["streak_threshold"],
        "emotion": ["min_mood_variety", "min_positive_moods", "balance_threshold", "duration_months"],
        "memory": ["min_reviewed_entries", "min_review_age_years"],
    };

    function hideAllExtraFields() {
        for (let fields of Object.values(fieldMap)) {
            fields.forEach(id => {
                const row = document.querySelector(`#id_${id}`)?.closest(".form-row") || 
                             document.querySelector(`#id_${id}`)?.closest(".form-group");
                if (row) row.style.display = "none";
            });
        }
    }

    function showFieldsForType(type) {
        hideAllExtraFields();
        if (fieldMap[type]) {
            fieldMap[type].forEach(id => {
                const row = document.querySelector(`#id_${id}`)?.closest(".form-row") || 
                             document.querySelector(`#id_${id}`)?.closest(".form-group");
                if (row) row.style.display = "";
            });
        }
    }

    // Initial setup
    if (typeField) {
        showFieldsForType(typeField.value);
        typeField.addEventListener("change", function () {
            showFieldsForType(this.value);
        });
    }
});
