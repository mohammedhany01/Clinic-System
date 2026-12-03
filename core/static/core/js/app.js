const API = "/api/";

// جلب إحصائيات العيادة
async function loadDashboard() {
    try {
        const response = await fetch(`${API}dashboard/`);

        if (!response.ok) {
            throw new Error("Failed to load dashboard");
        }

        const data = await response.json();

        console.log("Dashboard:", data);

        // اربط الأرقام بعناصر HTML لو موجودة
        const patients = document.querySelector("#patients-count");
        const doctors = document.querySelector("#doctors-count");
        const appointments = document.querySelector("#appointments-count");
        const payments = document.querySelector("#payments-count");

        if (patients) patients.textContent = data.patients;
        if (doctors) doctors.textContent = data.doctors;
        if (appointments) appointments.textContent = data.appointments;
        if (payments) payments.textContent = data.payments;

    } catch (error) {
        console.error("Dashboard Error:", error);
    }
}


// جلب بيانات من أي جدول
async function getData(endpoint) {
    try {
        const response = await fetch(`${API}${endpoint}/`);

        if (!response.ok) {
            throw new Error("Failed to fetch data");
        }

        return await response.json();

    } catch (error) {
        console.error(error);
        return [];
    }
}


// إضافة بيانات
async function addData(endpoint, data) {
    try {
        const response = await fetch(`${API}${endpoint}/`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (!response.ok) {
            console.error(result);
            throw new Error("Failed to add data");
        }

        return result;

    } catch (error) {
        console.error(error);
        return null;
    }
}


// حذف بيانات
async function deleteData(endpoint, id) {
    try {
        const response = await fetch(`${API}${endpoint}/${id}/`, {
            method: "DELETE"
        });

        if (!response.ok) {
            throw new Error("Failed to delete data");
        }

        return true;

    } catch (error) {
        console.error(error);
        return false;
    }
}


// تعديل بيانات
async function updateData(endpoint, id, data) {
    try {
        const response = await fetch(`${API}${endpoint}/${id}/`, {
            method: "PATCH",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (!response.ok) {
            console.error(result);
            throw new Error("Failed to update data");
        }

        return result;

    } catch (error) {
        console.error(error);
        return null;
    }
}


// تشغيل Dashboard
document.addEventListener("DOMContentLoaded", loadDashboard);