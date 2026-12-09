/*
  Warnings:

  - Added the required column `challengeTag` to the `XssLeak` table without a default value. This is not possible if the table is not empty.
  - Added the required column `challengeTag` to the `XssPetition` table without a default value. This is not possible if the table is not empty.

*/
-- AlterTable
ALTER TABLE "XssLeak" ADD COLUMN     "challengeTag" TEXT NOT NULL;

-- AlterTable
ALTER TABLE "XssPetition" ADD COLUMN     "challengeTag" TEXT NOT NULL;
