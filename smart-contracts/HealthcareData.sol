// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract HealthcareData {
    struct HealthRecord {
        string data;
        uint256 timestamp;
        address provider;
    }
    
    mapping(address => mapping(string => HealthRecord)) private patientRecords;
    
    event HealthDataStored(address indexed patient, string indexed dataId);
    
    function storeHealthData(address patient, string memory dataId, string memory data) public {
        patientRecords[patient][dataId] = HealthRecord(
            data,
            block.timestamp,
            msg.sender
        );
        emit HealthDataStored(patient, dataId);
    }
    
    function getHealthData(address patient, string memory dataId) public view returns (HealthRecord memory) {
        return patientRecords[patient][dataId];
    }
}