const adminUser = process.env.NODE_RED_ADMIN_USER || "admin";
const passwordHash = process.env.NODE_RED_ADMIN_PASSWORD_HASH;
const credentialSecret = process.env.NODE_RED_CREDENTIAL_SECRET;

if (!passwordHash || !credentialSecret) {
    throw new Error("Node-RED authentication variables are missing.");
}

module.exports = {
    adminAuth: {
        type: "credentials",
        users: [
            {
                username: adminUser,
                password: passwordHash,
                permissions: "*"
            }
        ]
    },
    credentialSecret: credentialSecret
};