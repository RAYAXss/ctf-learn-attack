/*
  Warnings:

  - Added the required column `challengeTag` to the `IdorReceipt` table without a default value. This is not possible if the table is not empty.

*/
-- AlterTable
ALTER TABLE "IdorReceipt" ADD COLUMN     "challengeTag" TEXT NOT NULL;
