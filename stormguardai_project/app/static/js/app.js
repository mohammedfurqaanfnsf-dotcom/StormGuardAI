
console.log("StormGuardAI loaded");

/*
=========================================================
STORMGUARDAI REAL BROWSER LOCATION
=========================================================
*/

window.StormGuardLocation = {

    getCurrentLocation: function (successCallback, errorCallback) {

        if (!navigator.geolocation) {

            if (errorCallback) {
                errorCallback({
                    code: 0,
                    message: "Geolocation is not supported by this browser."
                });
            }

            return;
        }

        navigator.geolocation.getCurrentPosition(

            function (position) {

                const location = {

                    latitude: position.coords.latitude,

                    longitude: position.coords.longitude,

                    accuracy: position.coords.accuracy

                };

                console.log("Real browser location:", location);

                if (successCallback) {
                    successCallback(location);
                }

            },

            function (error) {

                console.error(
                    "Location error:",
                    error.message
                );

                if (errorCallback) {
                    errorCallback(error);
                }

            },

            {
                enableHighAccuracy: true,

                timeout: 15000,

                maximumAge: 0
            }
        );
    }
};


/*
=========================================================
TEST LOCATION BUTTON
=========================================================
*/

/*
=========================================================
GET AND SAVE USER LOCATION
=========================================================
*/

document.addEventListener("DOMContentLoaded", function () {

    const locationButton =
        document.getElementById("getLocationButton");

    if (!locationButton) {
        return;
    }

    locationButton.addEventListener("click", function () {

        const status =
            document.getElementById("locationStatus");

        if (status) {
            status.textContent =
                "📡 Detecting your current location...";
        }

        locationButton.disabled = true;

        StormGuardLocation.getCurrentLocation(

            async function (location) {

                try {

                    if (status) {
                        status.textContent =
                            "📍 Location detected. Saving...";
                    }

                    const response = await fetch("/api/location", {
                        method: "POST",

                        headers: {
                            "Content-Type": "application/json"
                        },

                        credentials: "same-origin",

                        body: JSON.stringify({
                            latitude: location.latitude,
                            longitude: location.longitude,
                            accuracy: location.accuracy
                        })
                    });

                    const result = await response.json();

                    if (!response.ok || !result.success) {
                        throw new Error(
                            result.message ||
                            "Unable to save your location."
                        );
                    }

                    if (status) {
                        status.textContent =
                            "✅ Location saved successfully!" +
                            "\nLatitude: " +
                            location.latitude.toFixed(6) +
                            "\nLongitude: " +
                            location.longitude.toFixed(6) +
                            "\nAccuracy: ±" +
                            Math.round(location.accuracy) +
                            " meters";
                    }

                    console.log(
                        "StormGuardAI location saved:",
                        result.location
                    );

                } catch (error) {

                    console.error(
                        "Location save error:",
                        error
                    );

                    if (status) {
                        status.textContent =
                            "⚠️ Location detected, but could not " +
                            "be saved. " + error.message;
                    }

                } finally {

                    locationButton.disabled = false;

                }
            },

            function (error) {

                if (status) {

                    if (error.code === 1) {
                        status.textContent =
                            "⚠️ Location permission was denied.";

                    } else if (error.code === 2) {
                        status.textContent =
                            "⚠️ Your location could not be determined.";

                    } else if (error.code === 3) {
                        status.textContent =
                            "⚠️ Location request timed out.";

                    } else {
                        status.textContent =
                            "⚠️ Unable to access your location.";
                    }
                }

                locationButton.disabled = false;

            }
        );
    });

});